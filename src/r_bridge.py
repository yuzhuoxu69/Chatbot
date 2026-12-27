"""Local analytics adapter with isolated scratch space and immutable CSV snapshots."""
import json
import logging
import math
from collections import Counter
import subprocess
import tempfile
from pathlib import Path

import duckdb
import pandas as pd

from .export_survey_data import specifications, export

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database/nhanes.duckdb"
FILES = {"survey": "weighted_vs_unweighted.csv", "regression": "regression_results.csv"}


def read_database():
    return duckdb.connect(str(DB), read_only=True)


def validate_batch(operation, rows):
    """Reject partial batches and invalid estimates before constructing tool responses."""
    if operation == "survey":
        expected = Counter((s["name"], s["group"], s["design"]) for s in specifications())
        actual = Counter((r["analysis"], r["group"], r["design"]) for r in rows)
        if actual != expected:
            raise ValueError("Incomplete or duplicate survey domains")
    else:
        expected = {(f"Model {i}", sample) for i in (1, 2, 3)
                    for sample in ("Original", "Common") if i != 3 or sample == "Original"}
        fits = Counter((r["model"], r["sample"]) for r in rows if r["term"] == "obesity")
        if fits != Counter(expected):
            raise ValueError("Missing or duplicate obesity contrasts")
    for row in rows:
        survey = operation == "survey"
        point = row["weighted" if survey else "OR"]
        lo, hi = row["lower"], row["upper"]
        if not all(isinstance(x, (float, int)) and math.isfinite(x)
                   for x in (point, lo, hi, row["se"])) or not lo <= point <= hi or row["se"] < 0:
            raise ValueError("Invalid estimate or confidence interval")
        if survey:
            if row["valid_n"] + row["excluded"] != row["group_n"]:
                raise ValueError("Inconsistent survey denominator")
            if row["type"] == "proportion" and not 0 <= lo <= hi <= 1:
                raise ValueError("Invalid proportion interval")
        elif not row["converged"] or lo <= 0 or not 0 <= row["p"] <= 1:
            raise ValueError("Invalid regression inference")


def load_results(operation, fresh=False, timeout=60):
    if operation not in FILES:
        raise ValueError("Unsupported R operation")
    if not fresh:
        path = ROOT / "docs" / FILES[operation]
        frame = pd.read_csv(path, keep_default_na=False, engine="python",
                            na_values=[""] if operation == "survey" else [])
        rows = frame.astype(object).where(frame.notna(), None).to_dict("records")
        validate_batch(operation, rows)
        return rows, dict(result_source=path.name, cached=True)
    with tempfile.TemporaryDirectory(prefix="nhanes-") as folder:
        if operation == "survey":
            with read_database() as db:
                export(db, list(specifications()), Path(folder))
        try:
            proc = subprocess.run(
                ["Rscript", "--vanilla", "R/analytics_bridge.R"], cwd=ROOT,
                input=json.dumps(dict(operation=operation, folder=folder)),
                capture_output=True, text=True, check=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("R analysis timed out") from exc
        except subprocess.CalledProcessError as exc:
            logging.getLogger(__name__).error("R failure: %s", exc.stderr)
            raise RuntimeError("R analysis failed. Check local logs.") from exc
        try:
            payload = json.loads(proc.stdout)
            rows = payload["rows"]
            if not isinstance(rows, list) or not rows or not isinstance(payload["warnings"], list):
                raise ValueError()
        except (KeyError, ValueError, TypeError) as exc:
            raise RuntimeError("Invalid R JSON response") from exc
        logging.getLogger(__name__).debug("R stderr: %s", proc.stderr)
        validate_batch(operation, rows)
        return rows, dict(result_source="Rscript / survey", cached=False,
                          batch_warnings=payload["warnings"])

"""Phase 4C contract, integration and independent snapshot checks."""
import json
import subprocess
from unittest.mock import patch

import duckdb
import pandas as pd
import pytest
from plotly.graph_objects import Figure

from src import r_bridge
from src.tool_registry import REGISTRY, call_tool
from src.tools.visualization_tools import CHARTS, render


def run(name, **params):
    result = call_tool(name, params)
    assert result["success"], result["error"]
    assert set(result) == {"success", "tool_name", "parameters", "data", "metadata", "warnings", "error"}
    json.dumps(result, allow_nan=False)
    return result


@pytest.mark.parametrize("name", REGISTRY)
def test_contract(name):
    spec = REGISTRY[name]
    json.dumps(spec, allow_nan=False)
    assert not spec["parameters"]["additionalProperties"]
    assert run(name, **spec["example"])["data"]


@pytest.mark.parametrize("name,params", [
    ("exec", {}), ("get_weighted_mean", {}), ("get_weighted_mean", {"variable": "height_cm"}),
    ("get_weighted_mean", {"variable": "age", "fresh": 1}),
    ("get_regression_results", {"model": "Model 4"}),
    ("get_dataset_summary", {"sql": "SELECT 1"}),
    ("get_participant_count", {"view": "adult_analysis; SELECT 1"}),
    ("get_group_distribution", {"variable": "participant_id"}),
    ("get_missing_summary", {"variable": "obesity", "view": "participant_master"}),
    ("get_weighted_prevalence", {"outcome": float("nan")}),
    ("get_grouped_prevalence", {"analysis": ["diabetes_by_age"]}),
    ("get_diabetes_by_age", {"code": "system()"}),
    ("get_diabetes_by_bmi", "not an object")])
def test_invalid(name, params):
    result = call_tool(name, params)
    assert not result["success"] and result["error"]
    json.dumps(result, allow_nan=False)


def test_readonly():
    with r_bridge.read_database() as db, pytest.raises(duckdb.Error):
        db.execute("CREATE TABLE phase4c_readonly_probe(i INT)")


def test_counts():
    assert run("get_participant_count")["data"][0]["n"] == 9254
    assert run("get_participant_count", view="adult_analysis")["data"][0]["n"] == 5569
    assert run("get_missing_summary", variable="bmi")["data"][0]["missing"] == 394
    rows = run("get_group_distribution", variable="obesity")["data"]
    assert sum(r["n"] for r in rows if r["category"] is None) == 394
    assert run("get_weighted_mean", variable="age")["data"][0]["events"] is None


@pytest.mark.parametrize("outcome,target", [("diabetes", .1176), ("obesity", .4251)])
def test_prevalence(outcome, target):
    row = run("get_weighted_prevalence", outcome=outcome)["data"][0]
    assert row["weighted"] == pytest.approx(target, abs=.00005)
    assert row["valid_n"] + row["excluded"] == row["group_n"]


def test_bmi():
    row = run("get_weighted_mean", variable="bmi")["data"][0]
    assert row["weighted"] == pytest.approx(29.805, abs=.0005)
    assert row["weight"] == "exam_weight" and row["pregnancy_excluded"] == 55


def test_models():
    result = run("compare_regression_models")
    assert [r["OR"] for r in result["data"]] == pytest.approx([2.57, 2.86, 3.21], abs=.005)
    assert "low residual df" in result["warnings"][0]
    assert result["data"][2]["residual_df"] == 2
    assert "Sparse" in run("get_diabetes_by_bmi")["warnings"][0]
    assert not run("get_diabetes_by_age")["warnings"]


def test_sensitivity():
    ref = pd.read_csv(r_bridge.ROOT / "docs/sensitivity_analysis.csv")
    actual = pd.DataFrame(run("get_sensitivity_analysis")["data"])
    for col in ("OR", "lower", "upper", "p", "n", "events"):
        assert actual[col].tolist() == pytest.approx(ref[col].tolist(), rel=1e-10)


@pytest.mark.parametrize("operation,tool,params", [
    ("survey", "get_diabetes_by_bmi", {}),
    ("regression", "get_regression_results", {"model": "Model 3"})])
def test_fresh(operation, tool, params):
    snapshot, _ = r_bridge.load_results(operation)
    fresh, meta = r_bridge.load_results(operation, fresh=True)
    assert not meta["cached"] and meta["batch_warnings"]
    assert len(fresh) == len(snapshot)
    for x, y in zip(fresh, snapshot):
        for key in x:
            if isinstance(x[key], (int, float)):
                assert x[key] == pytest.approx(y[key], rel=1e-9, abs=1e-13)
            elif x[key] is not None:
                assert x[key] == y[key]
    result = run(tool, fresh=True, **params)
    assert result["warnings"] and not result["metadata"]["cached"]


@pytest.mark.parametrize("failure", [subprocess.TimeoutExpired("Rscript", 1),
    subprocess.CalledProcessError(1, "Rscript", stderr="failed"), FileNotFoundError("Rscript missing")])
def test_r_failure(failure):
    with patch("src.r_bridge.subprocess.run", side_effect=failure) as proc:
        result = call_tool("compare_regression_models", {"fresh": True})
        assert not result["success"] and result["error"]
        assert not proc.call_args.kwargs.get("shell", False)


def test_bad_r_output():
    with patch("src.r_bridge.subprocess.run", return_value=subprocess.CompletedProcess([], 0, "log", "")):
        assert not call_tool("compare_regression_models", {"fresh": True})["success"]
    with pytest.raises(ValueError):
        r_bridge.load_results("arbitrary")


@pytest.mark.parametrize("chart", CHARTS)
def test_plot(chart):
    result = run("plot_" + chart)
    fig = render(result)
    assert isinstance(fig, Figure) and fig.data[0].error_x.array
    assert fig.layout.xaxis.type == ("log" if chart == "regression_forest" else "linear")
    assert result["metadata"]["title"] in fig.layout.title.text


def test_registry_options():
    from itertools import product
    from src.tools.database_tools import ADULT
    for name, spec in REGISTRY.items():
        fields = spec["parameters"]["properties"]
        choices = [[False] if k == "fresh" else v["enum"] for k, v in fields.items()]
        for values in product(*choices):
            params = dict(zip(fields, values))
            if params.get("view") == "participant_master" and params.get("variable") in ADULT:
                assert not call_tool(name, params)["success"]
            else:
                run(name, **params)


def test_offline_files():
    for key in CHARTS:
        html = (r_bridge.ROOT / "docs/figures" / (key + ".html")).read_text()
        assert "Plotly.newPlot" in html and "<script src=" not in html
        assert len(html) > 1000000


@pytest.mark.parametrize("mutation", ["missing", "duplicate", "nonfinite", "denominator"])
def test_damaged_snapshot(mutation):
    rows, _ = r_bridge.load_results("survey")
    if mutation == "missing":
        rows.pop()
    elif mutation == "duplicate":
        rows.append(rows[-1])
    elif mutation == "nonfinite":
        rows[0]["weighted"] = float("inf")
    else:
        rows[0]["valid_n"] -= 1
    with pytest.raises(ValueError):
        r_bridge.validate_batch("survey", rows)


def test_no_stderr_in_response():
    failure = subprocess.CalledProcessError(1, "Rscript", stderr="local-only path")
    with patch("src.r_bridge.subprocess.run", side_effect=failure):
        result = call_tool("compare_regression_models", {"fresh": True})
        assert not result["success"] and "local-only" not in json.dumps(result)

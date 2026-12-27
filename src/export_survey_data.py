"""Export the full survey sample, run R and verify estimates against read-only SQL."""
import json
import subprocess
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "data/processed/survey"
DOCS = ROOT / "docs"


def specifications():
    age = ("age_group", ["20–39", "40–59", "60+"])
    bmi = ("bmi_category", ["Underweight", "Normal weight", "Overweight", "Obesity"])
    jobs = [
        ("Mean age", "age", "Interview", None, 0),
        ("Mean BMI", "bmi", "MEC", None, 0),
        ("Mean HbA1c", "hba1c", "MEC", None, 0),
        ("Self-reported diabetes", "diagnosed_diabetes", "Interview", None, 6),
        ("Obesity", "obesity", "MEC", None, 8),
        ("Diabetes by age", "diagnosed_diabetes", "Interview", age, 6),
        ("Obesity by age", "obesity", "MEC", age, 8),
        ("BMI by sex", "bmi", "MEC", ("sex", ["1", "2"]), 4),
        ("Diabetes by BMI", "diagnosed_diabetes", "MEC", bmi, 9),
        ("HbA1c >=6.5%", "high_hba1c", "MEC", ("diabetes_status", ["2"]), 10),
    ]
    for name, outcome, design, groups, query in jobs:
        field, values = groups or ("", ["All"])
        for value in values:
            group = {"sex": {"1": "Male", "2": "Female"}.get(value),
                     "diabetes_status": "DIQ010=2"}.get(field, value)
            yield dict(name=name, outcome=outcome, design=design, field=field,
                       value=value, group=group, query=query,
                       type="mean" if outcome in ("age", "bmi", "hba1c") else "proportion",
                       bmi=outcome in ("bmi", "obesity") or field == "bmi_category")


def export(db, jobs, folder=WORK):
    folder.mkdir(parents=True, exist_ok=True)
    frame = db.sql("""
        SELECT m.participant_id, m.age, m.sex, m.bmi, m.hba1c, m.diabetes_status,
               m.interview_weight, m.exam_weight, m.strata, m.psu, a.age_group,
               a.known_pregnancy, a.bmi_category, a.obesity, a.diagnosed_diabetes
        FROM participant_master m LEFT JOIN adult_analysis a USING (participant_id)
        ORDER BY m.participant_id
    """).df()
    assert len(frame) == 9254 and frame.participant_id.is_unique and frame.notna().participant_id.all()
    assert frame.age_group.notna().equals(frame.age >= 20) and frame.age_group.count() == 5569
    frame.to_csv(folder / "sample.csv", index=False)
    (folder / "specs.json").write_text(json.dumps(jobs))


def markdown(frame):
    def line(values):
        return "| " + " | ".join(str(x).replace("|", "/") for x in values) + " |"
    return "\n".join([line(frame.columns), line(["---"] * len(frame.columns)),
                     *(line(row) for row in frame.itertuples(index=False, name=None))])


def validate(db, jobs, results):
    queries = [q for q in (ROOT / "sql/example_queries.sql").read_text().split(";") if q.strip()]
    phase3 = {i: db.sql(q).df() for i, q in enumerate(queries, 1)}
    assert len(phase3) == 10 and phase3[2].iloc[0, 1] == 5569
    full = db.sql("SELECT * FROM participant_master").df()
    adults = db.sql("SELECT *, (hba1c >= 6.5)::INTEGER AS high_hba1c FROM adult_analysis").df()
    assert adults.participant_id.is_unique and len(adults) == 5569
    comparisons = []
    for job, row in zip(jobs, results.itertuples(), strict=True):
        assert (job["name"], job["group"]) == (row.analysis, row.group)
        field, value, outcome = job["field"], job["value"], job["outcome"]
        weight = "exam_weight" if job["bmi"] or "hba1c" in outcome else "interview_weight"
        assert row.weight == weight
        group = adults
        if field:
            if field in ("sex", "diabetes_status"):
                value = int(value)
            group = adults[adults[field] == value]
        eligible = group[group[weight] > 0]
        keep = eligible
        if job["bmi"]:
            keep = eligible[~eligible.pregnancy_status.isin([1])]
        valid = keep[keep[outcome].notna()]
        assert (len(group), len(group)-len(eligible), len(eligible)-len(keep), len(keep)-len(valid),
                len(group)-len(valid), len(valid)) == (
                    row.group_n, row.weight_excluded, row.pregnancy_excluded,
                    row.missing + row.excluded_codes, row.excluded, row.valid_n)
        y, w = valid[outcome].astype(float), valid[weight]
        estimate = np.average(y, weights=w)
        # Sum linearized contributions by nested PSU. Include zero-contribution PSUs.
        keys = ["strata", "psu"]
        units = full[full[weight] > 0].groupby(keys).size()
        assert units.groupby(level=0).size().eq(2).all()
        totals = valid.assign(z=w * (y-estimate) / w.sum()).groupby(keys).z.sum()
        assert row.df == len(totals) - valid.strata.nunique()
        pairs = totals.reindex(units.index, fill_value=0).unstack()
        se = np.linalg.norm(pairs[1] - pairs[2])
        np.testing.assert_allclose([row.unweighted, row.weighted, row.se],
                                   [y.mean(), estimate, se], rtol=1e-10)
        assert row.se >= 0 and row.lower <= row.weighted <= row.upper
        if row.type == "proportion":
            assert 0 <= row.lower <= row.upper <= 1 and row.events == y.sum()
        # Reproduce the original denominator without the new weight or pregnancy rules.
        base = group[group[outcome].notna()]
        source = "Adult SQL"
        q = job["query"]
        if q:
            old = phase3[q]
            if field and q != 10:
                old = old[old[field] == value]
            assert old.valid_n.sum() == len(base)
            if q == 4:
                assert abs(old.mean_bmi.iloc[0] - base.bmi.mean()) <= 0.000501
            else:
                assert old.numerator.sum() == base[outcome].sum()
            source = f"Q{q}"
        else:
            sql = f"SELECT count({outcome}), avg({outcome}) FROM adult_analysis"
            n, mean = db.execute(sql).fetchone()
            assert n == len(base) and np.isclose(mean, base[outcome].mean())
        comparisons.append([row.analysis, row.group, source, len(base), round(base[outcome].mean(), 6),
                            len(base) - eligible[outcome].count(), eligible[outcome].count() - len(valid),
                            row.valid_n, round(row.unweighted, 6)])
    return pd.DataFrame(comparisons, columns=["Analysis", "Group", "Reference", "Old N", "Old estimate",
                                              "Lost to weight", "Lost to pregnancy", "New N", "New estimate"])


def publish(results, checks):
    audit = pd.read_csv(WORK / "designs.csv")
    assert audit.n.tolist() == [9254, 8704, 5569, 5265]
    assert (audit.df == 15).all() and (audit.singleton_strata == 0).all()
    results.to_csv(DOCS / "weighted_vs_unweighted.csv", index=False, float_format="%.12g")
    display = []
    for r in results.itertuples():
        p = r.type == "proportion"
        def fmt(x):
            return f"{x:.2%}" if p else f"{x:.3f}"
        display.append([r.analysis, r.group, r.design, r.valid_n, int(r.events) if p else "—",
                        fmt(r.unweighted), fmt(r.weighted), fmt(r.se),
                        f"{fmt(r.lower)} to {fmt(r.upper)}", r.df,
                        "Unstable" if r.warnings != "None" else ""])
    estimates = pd.DataFrame(display, columns=["Analysis", "Group", "Design", "N", "Events", "Raw",
                                               "Weighted", "SE", "95% CI", "df", "Flag"])
    warnings = results.loc[results.warnings != "None", ["analysis", "group", "warnings"]]
    report = [
        "# NHANES 2017–2018 | Survey-weighted adult estimates",
        "Adults aged 20 years or older. Raw and weighted estimates use identical participants within each row. "
        "Age is in years, BMI in kg/m² and mean HbA1c in percent. Proportion SEs are on the percentage-point scale. "
        "Diabetes denotes self-report. The final row describes a laboratory threshold among respondents answering No.",
        "BMI analyses exclude known pregnancy only. Unknown and unavailable status remain eligible. "
        "These cross-sectional summaries do not establish causality, clinical diagnoses or statistically significant differences.",
        markdown(estimates), "## Reliability alerts", markdown(warnings),
        "The underweight estimate is unsuitable for reliable comparisons. Only one adult reported diabetes. "
        "Two strata have one contributing PSU each. The wide interval reflects substantial uncertainty.",
        "## Denominator audit",
        "Exclusions are sequential within each target group. Excluded codes are DIQ010 values 3, 7 or 9. "
        "BMI strata require observed BMI, so 394 adults without BMI fall outside the four groups.",
        markdown(results[["analysis", "group", "group_n", "weight_excluded", "pregnancy_excluded",
                          "missing", "excluded_codes", "excluded", "valid_n"]]),
        "[Methods](survey_methodology.md) · [Validation](statistical_validation.md) · [Machine-readable results](weighted_vs_unweighted.csv)"]
    validation = [
        "# Statistical validation | NHANES 2017–2018", "## Survey design counts", markdown(audit),
        "## Phase 3 reconciliation",
        "All ten original queries ran read-only. Q numbers identify the original query, with counts pooled for overall proportions. "
        "Adult SQL denotes a new aggregate on the unchanged view where no Phase 3 query directly estimated the overall mean. "
        "Proportions are fractions. Losses below count only participants previously contributing a usable outcome.",
        markdown(checks),
        "No previously valid outcome was lost to weight eligibility. For example, the 466 unavailable HbA1c results "
        "among adults answering No split into 255 without positive exam weight and 211 missing measurements among eligible adults. "
        "BMI exclusions remove 55 known pregnancies, including 29 obesity events. The original Q9 missing-BMI group "
        "is outside the four defined BMI categories. No unexplained denominator differences remained.",
        "## Independent checks",
        "Python verified unique IDs, group sizes, event totals, exclusions, design weights, confidence bounds and domain df. "
        "It recomputed weighted means and Taylor SEs from DuckDB. For each of 15 strata, the two PSU totals of "
        "w(y − estimate)/sum(w) were differenced, counting zero contributions outside the domain. "
        "The square root of the sum of squared differences matched R to relative tolerance 1e-10 for all rows. "
        "These checks validate implementation, not the reliability of a sparse domain."]
    for file, sections in [("weighted_descriptive_report.md", report), ("statistical_validation.md", validation)]:
        (DOCS / file).write_text("\n\n".join(sections) + "\n", encoding="utf-8")


if __name__ == "__main__":
    with duckdb.connect(str(ROOT / "database/nhanes.duckdb"), read_only=True) as db:
        jobs = list(specifications())
        export(db, jobs)
        subprocess.run(["Rscript", "R/weighted_descriptive.R", str(WORK)], cwd=ROOT, check=True)
        results = pd.read_csv(WORK / "results.csv", keep_default_na=False, na_values=[""])
        publish(results, validate(db, jobs, results))
        print(f"Validated {len(results)} estimates.")

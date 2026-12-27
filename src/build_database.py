"""Build the NHANES database and reproducible unweighted reports."""
from pathlib import Path

import duckdb
import pandas as pd
import pyreadstat

if __package__:
    from .explore_data import CODES, table
else:
    from explore_data import CODES, table

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database/nhanes.duckdb"
SQL = ROOT / "sql"
DOCS = ROOT / "docs"
SOURCES = {
    "DEMO_J": ("demographics", 9254, 46),
    "BMX_J": ("body_measures", 8704, 21),
    "DIQ_J": ("diabetes_questionnaire", 8897, 54),
    "GHB_J": ("glycohemoglobin", 6401, 2),
}
FIELDS = dict(zip(
    "SEQN RIDAGEYR RIAGENDR RIDRETH3 DMDEDUC2 INDFMPIR RIDEXPRG BMXWT BMXHT BMXBMI DIQ010 LBXGH WTINT2YR WTMEC2YR SDMVSTRA SDMVPSU".split(),
    "participant_id age sex race_ethnicity education poverty_income_ratio pregnancy_status weight_kg height_cm bmi diabetes_status hba1c interview_weight exam_weight strata psu".split(),
    strict=True))
LABELS = {**CODES, "RIDEXPRG": {1: "Pregnant", 2: "Not pregnant", 3: "Undetermined"}}
FLAGS = {"has_bmx_record": "body_measures", "has_diq_record": "diabetes_questionnaire",
         "has_ghb_record": "glycohemoglobin"}
DERIVED = {
    "age_group": "Age in years grouped as 20–39, 40–59 or 60+.",
    "bmi_category": "BMI <18.5 Underweight, [18.5,25) Normal weight, [25,30) Overweight, >=30 Obesity.",
    "obesity": "BMI >=30 gives 1, below 30 gives 0.",
    "diagnosed_diabetes": "Self-report only. DIQ010 1 gives 1, 2 gives 0, all others NULL.",
    "hba1c_category": "HbA1c (%) <5.7 Normal range, [5.7,6.5) Prediabetes range, >=6.5 Diabetes range. Laboratory ranges only.",
    "known_pregnancy": "RIDEXPRG 1 gives 1, 2 gives 0, unknown or unavailable gives NULL.",
}


def validate_ids(ids):
    if (ids.isna().any() or not ids.is_unique or not ids.mod(1).eq(0).all()
            or not ((ids >= -(2**63)) & (ids < 2**63)).all()):
        raise ValueError("SEQN must contain unique non-null BIGINT values")


def queries():
    return [q.strip() for q in (SQL / "example_queries.sql").read_text().split(";") if q.strip()]


def build(con):
    dictionary = []
    con.execute("BEGIN TRANSACTION")
    try:
        con.execute("DROP VIEW IF EXISTS adult_analysis")
        con.execute("DROP VIEW IF EXISTS participant_master")
        for file, (name, n, width) in SOURCES.items():
            frame, meta = pyreadstat.read_xport(ROOT / "data/raw" / f"{file}.xpt")
            validate_ids(frame.SEQN)
            if frame.shape != (n, width):
                raise ValueError(f"Unexpected dimensions for {file}")
            frame["SEQN"] = frame.SEQN.astype("int64")
            con.register("raw_input", frame)
            con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM raw_input")
            con.execute(f"ALTER TABLE {name} ADD PRIMARY KEY (SEQN)")
            con.unregister("raw_input")
            for column in frame:
                alias = FIELDS.get(column, "")
                codes = LABELS.get(column, {})
                notes = ", ".join(f"{k}={v}" for k, v in codes.items())
                if codes and not frame[column].dropna().isin(codes).all():
                    notes += " | Unlisted codes pending verification"
                if column == "SEQN" and file != "DEMO_J":
                    notes = "Component key linked to demographics.SEQN"
                if column in ("RIDAGEYR", "INDFMPIR"):
                    notes = "80 means 80+" if column == "RIDAGEYR" else "5 means 5+"
                url = f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/{file}.htm#{column}"
                dictionary.append([name, column, alias, meta.column_names_to_labels[column],
                                   "BIGINT" if column == "SEQN" else "DOUBLE",
                                   notes or ("Raw field only. Code interpretation pending." if not alias else "Unchanged"), url])
        con.execute((SQL / "create_views.sql").read_text())
        for view, expected in [("participant_master", 9254), ("adult_analysis", 5569)]:
            counts = con.execute(f"SELECT count(*), count(DISTINCT participant_id) FROM {view}").fetchone()
            if counts != (expected, expected):
                raise ValueError(f"Invalid cardinality in {view}: {counts}")
        for name in FLAGS.values():
            if con.execute(f"SELECT count(*) FROM {name} ANTI JOIN demographics USING (SEQN)").fetchone()[0]:
                raise ValueError(f"Unmatched IDs in {name}")
        for flag, source in FLAGS.items():
            dictionary.append(["participant_master", "", flag, "Component membership", "BOOLEAN",
                               f"True when SEQN exists in {source}", ""])
        types = dict(row[:2] for row in con.execute("DESCRIBE adult_analysis").fetchall())
        for field, note in DERIVED.items():
            dictionary.append(["adult_analysis", "", field, "Derived", types[field], note, ""])
        reports = render(con)
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise
    pd.DataFrame(dictionary, columns="relation raw_variable analysis_variable label sql_type definition cdc_source".split()).to_csv(
        DOCS / "data_dictionary.csv", index=False)
    for file, content in reports.items():
        (DOCS / file).write_text(content + "\n", encoding="utf-8")


def render(con):
    def result(sql):
        cursor = con.execute(sql)
        return table([item[0] for item in cursor.description],
                     [["NULL" if x is None else x for x in row] for row in cursor.fetchall()])

    validation = ["# SQL validation | Unweighted sample results",
                  "Run order follows [example queries](../sql/example_queries.sql). Proportions are fractions, rounded to five decimals. "
                  "Within each displayed group, valid_n is the denominator and excluded_n counts unavailable outcomes. "
                  "Query 10 starts with DIQ010 = 2 only. No survey weights or clinical diagnoses are applied."]
    for query in queries():
        validation.extend(["## " + query.splitlines()[0][3:], result(query)])
    sizes = []
    for name in [v[0] for v in SOURCES.values()] + ["participant_master", "adult_analysis"]:
        sizes.append([name, con.execute(f"SELECT count(*) FROM {name}").fetchone()[0],
                      len(con.execute(f"DESCRIBE {name}").fetchall())])
    cleaning = ["# NHANES 2017–2018 | Cleaning and transformation",
                "All counts are unweighted. The build validates complete, unique, integral SEQN values before conversion to BIGINT. "
                "It preserves every source row, special code, extreme value and zero weight. No imputation or global complete-case filtering is applied.",
                table(["Relation", "Rows", "Columns"], sizes),
                "## Component availability across all participants",
                "Absent records and null fields within records are counted separately. Absence alone does not establish why a measurement is unavailable.",
                result("""SELECT 'BMI' AS field, countif(NOT has_bmx_record) AS absent,
                          countif(has_bmx_record AND bmi IS NULL) AS missing_in_record, count(bmi) AS observed FROM participant_master
                          UNION ALL SELECT 'DIQ010', countif(NOT has_diq_record), countif(has_diq_record AND diabetes_status IS NULL), count(diabetes_status) FROM participant_master
                          UNION ALL SELECT 'HbA1c', countif(NOT has_ghb_record), countif(has_ghb_record AND hba1c IS NULL), count(hba1c) FROM participant_master"""),
                "## Adult distributions",
                "Only age ≥20 defines the cohort. Missing inputs propagate to NULL. Borderline, refused and unknown responses remain in diabetes_status. "
                "The public pregnancy field covers women aged 20–44 only. NULL cannot establish absence of pregnancy. "
                "The obesity example includes all adults with BMI. HbA1c categories describe laboratory ranges only and cannot confirm diabetes."]
    for field, note in {**DERIVED, "diabetes_status": "Original DIQ010 codes."}.items():
        cleaning.extend(["### " + field, note, result(f"SELECT {field}, count(*) AS participants FROM adult_analysis GROUP BY 1 ORDER BY 1")])
    cleaning.append("See the [dictionary](data_dictionary.csv) for CDC references and the [query results](sql_validation_results.md) for denominators.")
    return {"data_cleaning_report.md": "\n\n".join(cleaning),
            "sql_validation_results.md": "\n\n".join(validation)}


if __name__ == "__main__":
    DB.parent.mkdir(exist_ok=True)
    with duckdb.connect(str(DB)) as connection:
        build(connection)
    print(f"Built {DB}")

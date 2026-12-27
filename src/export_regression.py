"""Read-only export for R with independent raw-code and cohort checks."""
import sys
import duckdb

with duckdb.connect("database/nhanes.duckdb", read_only=True) as db:
    data = db.sql("""
        SELECT p.* EXCLUDE (hba1c), a.obesity, a.diagnosed_diabetes, a.known_pregnancy
        FROM participant_master p LEFT JOIN adult_analysis a USING (participant_id)
        ORDER BY participant_id
    """).df()
    assert len(data) == 9254 and data.participant_id.is_unique
    errors = db.sql("""
        SELECT count(*) FROM adult_analysis a
        LEFT JOIN demographics d ON a.participant_id = d.SEQN
        LEFT JOIN diabetes_questionnaire q ON a.participant_id = q.SEQN
        LEFT JOIN body_measures b ON a.participant_id = b.SEQN
        WHERE a.diagnosed_diabetes IS DISTINCT FROM
              (CASE q.DIQ010 WHEN 1 THEN 1 WHEN 2 THEN 0 END)
           OR a.obesity IS DISTINCT FROM (b.BMXBMI >= 30)::INT
           OR a.known_pregnancy IS DISTINCT FROM
              (CASE d.RIDEXPRG WHEN 1 THEN 1 WHEN 2 THEN 0 END)
           OR a.exam_weight IS DISTINCT FROM d.WTMEC2YR
           OR a.strata IS DISTINCT FROM d.SDMVSTRA OR a.psu IS DISTINCT FROM d.SDMVPSU
    """).fetchall()[0][0]
    assert errors == 0
    # Independent membership masks for validation only.
    data["check_primary"] = (
        data.age.ge(20) & data.exam_weight.gt(0) & data.bmi.notna()
        & data.diabetes_status.isin([1, 2]) & ~data.pregnancy_status.isin([1])
    )
    data["check_full"] = (data.check_primary & data.sex.isin([1, 2])
                          & data.race_ethnicity.isin([1, 2, 3, 4, 6, 7])
                          & data.education.isin(range(1, 6)) & data.poverty_income_ratio.notna())
    data.to_csv(sys.argv[1], index=False)

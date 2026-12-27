CREATE OR REPLACE MACRO classify_bmi(x) AS CASE
    WHEN x < 18.5 THEN 'Underweight'
    WHEN x < 25 THEN 'Normal weight'
    WHEN x < 30 THEN 'Overweight'
    WHEN x >= 30 THEN 'Obesity' END;

CREATE OR REPLACE MACRO classify_hba1c(x) AS CASE
    WHEN x < 5.7 THEN 'Normal range'
    WHEN x < 6.5 THEN 'Prediabetes range'
    WHEN x >= 6.5 THEN 'Diabetes range' END;

CREATE OR REPLACE VIEW participant_master AS
SELECT d.SEQN AS participant_id, d.RIDAGEYR AS age, d.RIAGENDR AS sex,
       d.RIDRETH3 AS race_ethnicity, d.DMDEDUC2 AS education,
       d.INDFMPIR AS poverty_income_ratio, d.RIDEXPRG AS pregnancy_status,
       b.BMXWT AS weight_kg, b.BMXHT AS height_cm, b.BMXBMI AS bmi,
       q.DIQ010 AS diabetes_status, g.LBXGH AS hba1c,
       d.WTINT2YR AS interview_weight, d.WTMEC2YR AS exam_weight,
       d.SDMVSTRA AS strata, d.SDMVPSU AS psu,
       b.SEQN IS NOT NULL AS has_bmx_record,
       q.SEQN IS NOT NULL AS has_diq_record,
       g.SEQN IS NOT NULL AS has_ghb_record
FROM demographics d
LEFT JOIN body_measures b ON b.SEQN = d.SEQN
LEFT JOIN diabetes_questionnaire q ON q.SEQN = d.SEQN
LEFT JOIN glycohemoglobin g ON g.SEQN = d.SEQN;

CREATE OR REPLACE VIEW adult_analysis AS
SELECT *,
       CASE WHEN age < 40 THEN '20–39' WHEN age < 60 THEN '40–59' ELSE '60+' END AS age_group,
       classify_bmi(bmi) AS bmi_category,
       (bmi >= 30)::INTEGER AS obesity,
       CASE diabetes_status WHEN 1 THEN 1 WHEN 2 THEN 0 END AS diagnosed_diabetes,
       classify_hba1c(hba1c) AS hba1c_category,
       CASE pregnancy_status WHEN 1 THEN 1 WHEN 2 THEN 0 END AS known_pregnancy
FROM participant_master
WHERE age >= 20;

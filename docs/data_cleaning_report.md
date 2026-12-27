# NHANES 2017–2018 | Cleaning and transformation

All counts are unweighted. The build validates complete, unique, integral SEQN values before conversion to BIGINT. It preserves every source row, special code, extreme value and zero weight. No imputation or global complete-case filtering is applied.

| Relation | Rows | Columns |
| --- | --- | --- |
| demographics | 9254 | 46 |
| body_measures | 8704 | 21 |
| diabetes_questionnaire | 8897 | 54 |
| glycohemoglobin | 6401 | 2 |
| participant_master | 9254 | 19 |
| adult_analysis | 5569 | 25 |

## Component availability across all participants

Absent records and null fields within records are counted separately. Absence alone does not establish why a measurement is unavailable.

| field | absent | missing_in_record | observed |
| --- | --- | --- | --- |
| BMI | 550 | 699 | 8005 |
| DIQ010 | 357 | 0 | 8897 |
| HbA1c | 2853 | 356 | 6045 |

## Adult distributions

Only age ≥20 defines the cohort. Missing inputs propagate to NULL. Borderline, refused and unknown responses remain in diabetes_status. The public pregnancy field covers women aged 20–44 only. NULL cannot establish absence of pregnancy. The obesity example includes all adults with BMI. HbA1c categories describe laboratory ranges only and cannot confirm diabetes.

### age_group

Age in years grouped as 20–39, 40–59 or 60+.

| age_group | participants |
| --- | --- |
| 20–39 | 1687 |
| 40–59 | 1732 |
| 60+ | 2150 |

### bmi_category

BMI <18.5 Underweight, [18.5,25) Normal weight, [25,30) Overweight, >=30 Obesity.

| bmi_category | participants |
| --- | --- |
| Normal weight | 1255 |
| Obesity | 2171 |
| Overweight | 1667 |
| Underweight | 82 |
| NULL | 394 |

### obesity

BMI >=30 gives 1, below 30 gives 0.

| obesity | participants |
| --- | --- |
| 0 | 3004 |
| 1 | 2171 |
| NULL | 394 |

### diagnosed_diabetes

Self-report only. DIQ010 1 gives 1, 2 gives 0, all others NULL.

| diagnosed_diabetes | participants |
| --- | --- |
| 0 | 4517 |
| 1 | 876 |
| NULL | 176 |

### hba1c_category

HbA1c (%) <5.7 Normal range, [5.7,6.5) Prediabetes range, >=6.5 Diabetes range. Laboratory ranges only.

| hba1c_category | participants |
| --- | --- |
| Diabetes range | 745 |
| Normal range | 2722 |
| Prediabetes range | 1551 |
| NULL | 551 |

### known_pregnancy

RIDEXPRG 1 gives 1, 2 gives 0, unknown or unavailable gives NULL.

| known_pregnancy | participants |
| --- | --- |
| 0 | 966 |
| 1 | 55 |
| NULL | 4548 |

### diabetes_status

Original DIQ010 codes.

| diabetes_status | participants |
| --- | --- |
| 1.0 | 876 |
| 2.0 | 4517 |
| 3.0 | 172 |
| 9.0 | 4 |

See the [dictionary](data_dictionary.csv) for CDC references and the [query results](sql_validation_results.md) for denominators.

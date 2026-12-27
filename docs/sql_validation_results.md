# SQL validation | Unweighted sample results

Run order follows [example queries](../sql/example_queries.sql). Proportions are fractions, rounded to five decimals. Within each displayed group, valid_n is the denominator and excluded_n counts unavailable outcomes. Query 10 starts with DIQ010 = 2 only. No survey weights or clinical diagnoses are applied.

## 1. Total participants

| basis | participants |
| --- | --- |
| unweighted | 9254 |

## 2. Adults aged 20+

| basis | adults |
| --- | --- |
| unweighted | 5569 |

## 3. Adult age group and sex distribution

| basis | age_group | sex | participants |
| --- | --- | --- | --- |
| unweighted | 20–39 | 1.0 | 800 |
| unweighted | 20–39 | 2.0 | 887 |
| unweighted | 40–59 | 1.0 | 813 |
| unweighted | 40–59 | 2.0 | 919 |
| unweighted | 60+ | 1.0 | 1089 |
| unweighted | 60+ | 2.0 | 1061 |

## 4. Mean adult BMI by sex

| basis | sex | valid_n | excluded_n | mean_bmi |
| --- | --- | --- | --- | --- |
| unweighted | 1.0 | 2493 | 209 | 29.382 |
| unweighted | 2.0 | 2682 | 185 | 30.288 |

## 5. Adult BMI distribution including missing values

| basis | bmi_category | participants |
| --- | --- | --- |
| unweighted | Normal weight | 1255 |
| unweighted | Obesity | 2171 |
| unweighted | Overweight | 1667 |
| unweighted | Underweight | 82 |
| unweighted | NULL | 394 |

## 6. Self-reported diabetes among adults with a yes or no response

| basis | age_group | numerator | denominator | valid_n | excluded_n | proportion |
| --- | --- | --- | --- | --- | --- | --- |
| unweighted | 20–39 | 36 | 1663 | 1663 | 24 | 0.02165 |
| unweighted | 40–59 | 228 | 1677 | 1677 | 55 | 0.13596 |
| unweighted | 60+ | 612 | 2053 | 2053 | 97 | 0.2981 |

## 7. Mean adult HbA1c (%) by original DIQ010 code

| basis | diabetes_status | valid_n | excluded_n | mean_hba1c |
| --- | --- | --- | --- | --- |
| unweighted | 1.0 | 804 | 72 | 7.4 |
| unweighted | 2.0 | 4051 | 466 | 5.55 |
| unweighted | 3.0 | 159 | 13 | 6.239 |
| unweighted | 9.0 | 4 | 0 | 5.5 |

## 8. Obesity among adults with BMI, regardless of pregnancy status

| basis | age_group | numerator | denominator | valid_n | excluded_n | proportion |
| --- | --- | --- | --- | --- | --- | --- |
| unweighted | 20–39 | 636 | 1574 | 1574 | 113 | 0.40407 |
| unweighted | 40–59 | 736 | 1638 | 1638 | 94 | 0.44933 |
| unweighted | 60+ | 799 | 1963 | 1963 | 187 | 0.40703 |

## 9. Self-reported diabetes by BMI category. NULL is a separate missing-BMI group.

| basis | bmi_category | numerator | denominator | valid_n | excluded_n | proportion |
| --- | --- | --- | --- | --- | --- | --- |
| unweighted | Normal weight | 106 | 1217 | 1217 | 38 | 0.0871 |
| unweighted | Obesity | 454 | 2090 | 2090 | 81 | 0.21722 |
| unweighted | Overweight | 254 | 1622 | 1622 | 45 | 0.1566 |
| unweighted | Underweight | 1 | 81 | 81 | 1 | 0.01235 |
| unweighted | NULL | 61 | 383 | 383 | 11 | 0.15927 |

## 10. Higher laboratory readings among adults reporting no diabetes

| basis | numerator | denominator | valid_n | excluded_n | proportion |
| --- | --- | --- | --- | --- | --- |
| unweighted | 150 | 4051 | 4051 | 466 | 0.03703 |

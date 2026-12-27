# Regression validation

## Study population

| stage | remaining | removed |
| --- | --- | --- |
| All ages | 9254 |    0 |
| Positive MEC weight | 8704 |  550 |
| Age 20+ | 5265 | 3439 |
| No known pregnancy | 5210 |   55 |
| Valid BMI and obesity | 5120 |   90 |
| Binary self-report | 4955 |  165 |

Python checks the view against raw DIQ010, BMXBMI, RIDEXPRG and survey fields through a read-only connection. Independent raw-code ID masks agree with every R model domain. IDs are unique. Three models use their own complete cases, with two further common-sample refits. The CSV counts exclusions from all 5,569 adults and separately from the eligible binary-outcome sample.

The model matrix was checked against raw reference codes 0, 1, 3 and 5 for obesity, sex, race/ethnicity and education. Education 7 and 9 are missing only in the analytical factor. Sampling weights agree with exam_weight to relative tolerance 1e-12. All models converged and passed finite coefficient, positive SE, interval, p-value and residual df checks. Two-sided p-values match summary.svyglm.

## Diagnostic screens

| fit | rank | columns | min_cell | max_vif | condition_index | max_abs_beta | max_se | separation_excluded | psus | strata |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Model 1 Original |  2 |  2 | 361 | 1.000000 | 1.000000 | 2.489482 | 0.1196986 | TRUE | 30 | 15 |
| Model 2 Original |  4 |  4 | 361 | 1.003482 | 1.061308 | 5.672419 | 0.2889274 | TRUE | 30 | 15 |
| Model 3 Original | 14 | 14 |  36 | 1.676268 | 2.364450 | 6.476046 | 0.4095755 | TRUE | 30 | 15 |
| Model 1 Common |  2 |  2 | 302 | 1.000000 | 1.000000 | 2.542408 | 0.1126702 | TRUE | 30 | 15 |
| Model 2 Common |  4 |  4 | 302 | 1.003013 | 1.056797 | 5.733992 | 0.3292521 | TRUE | 30 | 15 |

All fitted matrices have full column rank. For each design matrix X, a positive vector was constructed orthogonal to diag(2y−1)X by projecting weighted absolute residuals onto the orthogonal complement of the signed columns. Positive balance rules out complete or quasi-separation up to numerical tolerance. The maximum absolute balance error was required to be below 1e-9 times total mass.

Minimum cell counts are unweighted outcome counts within marginal factor levels. Counts below 10 are flagged. This screen cannot detect every sparse interaction. The largest dummy-column VIF and condition index use the survey-weighted correlation matrix without the intercept. Thresholds of 5 and 30 respectively are screening heuristics, not survey tests. Coefficient magnitude above 10 or SE above 5 prompts review.

All fits retain 30 nested PSUs and 15 strata. The full model is flagged for residual df below 5. A successful fit does not resolve low design information. Nonpositive df, rank failure, unresolved separation or convergence failure halts inference. There is no ordinary GLM or normal fallback.

## Model 3 marginal counts

| variable | level | no | yes |
| --- | --- | --- | --- |
| obesity | BMI <30 | 2202 | 302 |
| obesity | BMI >=30 | 1395 | 403 |
| sex | Male | 1710 | 392 |
| sex | Female | 1887 | 313 |
| race_ethnicity | Non-Hispanic White | 1333 | 255 |
| race_ethnicity | Mexican American |  442 | 101 |
| race_ethnicity | Other Hispanic |  316 |  60 |
| race_ethnicity | Non-Hispanic Black |  805 | 161 |
| race_ethnicity | Non-Hispanic Asian |  507 |  92 |
| race_ethnicity | Other or multiracial |  194 |  36 |
| education | College graduate or above |  911 | 127 |
| education | Some college or AA | 1201 | 221 |
| education | High school or GED |  866 | 175 |
| education | Grades 9-11 or no diploma |  384 |  91 |
| education | Below grade 9 |  235 |  91 |

## Reproduction

Run `Rscript R/survey_regression.R` at the project root. The script invokes the local Python virtual environment, uses a temporary CSV and writes only Phase 4B outputs. Machine-readable CSV files include unrounded coefficient and exposure results.

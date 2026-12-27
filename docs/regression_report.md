# Obesity and self-reported diabetes in US adults

NHANES 2017–2018 | Cross-sectional survey-weighted analysis

Among 4302 complete cases, the fully adjusted odds ratio for BMI ≥30 versus <30 kg/m² was 3.21 (95% CI 1.81–5.67, p = 0.0127). The association was positive in all three models. Model 3 has only two residual degrees of freedom, making its interval and p-value particularly sensitive to the variance estimate.

![Obesity odds ratios by model](figures/obesity_forest_plot.png)

## Study population

| stage | remaining | removed |
| --- | --- | --- |
| All ages | 9254 |    0 |
| Positive MEC weight | 8704 |  550 |
| Age 20+ | 5265 | 3439 |
| No known pregnancy | 5210 |   55 |
| Valid BMI and obesity | 5120 |   90 |
| Binary self-report | 4955 |  165 |

The full positive-weight MEC design precedes every subset. A total of 304 of 5,569 adults lacked positive MEC weight. Unknown or unavailable pregnancy status remains eligible. Self-report is Yes (DIQ010 1) versus No (2). Borderline, refusal, unknown and missing responses contribute to neither group. HbA1c plays no role.

## Models and common-sample sensitivity

| model | sample | n | events | residual_df | OR | lower | upper | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Model 1 | Original | 4955 | 815 | 14 | 2.5669 | 1.9857 | 3.3182 | 1.6427e-06 |
| Model 1 | Common | 4302 | 705 | 14 | 2.7740 | 2.1785 | 3.5323 | 3.1452e-07 |
| Model 2 | Original | 4955 | 815 | 12 | 2.8567 | 2.1500 | 3.7956 | 3.5406e-06 |
| Model 2 | Common | 4302 | 705 | 12 | 3.0922 | 2.3800 | 4.0176 | 6.9956e-07 |
| Model 3 | Original | 4302 | 705 |  2 | 3.2056 | 1.8110 | 5.6740 | 1.2732e-02 |
| Model 3 | Common | 4302 | 705 |  2 | 3.2056 | 1.8110 | 5.6740 | 1.2732e-02 |

Model 1 includes obesity alone. Model 2 adds age per decade and sex. Model 3 adds race/ethnicity, education and the income-to-poverty ratio per unit. Reference categories are BMI <30, male, non-Hispanic White and college graduate or above. Age and income ratio enter linearly on the log-odds scale. Released values are capped at 80 years and 5.0 respectively.

Model 3 loses 653 participants (110 events). Income is missing for 650, education is unavailable for 9 (refusal or unknown), and 6 lack both. No observations were imputed. Models 1 and 2 were refitted on exactly the Model 3 IDs. The common Model 3 row repeats the original fit.

Restricting to complete cases changes the Model 1 OR from 2.567 to 2.774 and Model 2 from 2.857 to 3.092. Within those same people, adding race/ethnicity, education and income changes the OR from 3.092 to 3.206. Changes can reflect selection, confounding and non-collapsibility of odds ratios. Complete-case selection can introduce bias.

## Joint survey Wald tests in Model 3

| term | F_statistic | numerator_df | denominator_df | p |
| --- | --- | --- | --- | --- |
| race_ethnicity | 5.222470 | 5 | 2 | 0.1684813 |
| education | 3.218895 | 4 | 2 | 0.2508206 |

Neither joint test crosses the nominal 0.05 threshold. Two denominator degrees of freedom limit precision. These results do not establish absence of association.

## Inference and limits

R survey::svyglm used a quasibinomial logit link and Taylor-linearized design covariance with nested masked PSUs, strata and two-year examination weights. All coefficient tests use two-sided t tails and 95% Wald intervals exp(beta ± t(.975, df) × SE). Residual df equals domain design df minus the number of slopes. Joint regTermTest Wald F tests use the same denominator df. The intercept exponentiates to baseline odds, not a contrast. No multiplicity adjustment was applied.

The 13 slopes in Model 3 consume 13 of 15 design df. Treat it as fragile. Model 2 offers a more precise demographic comparison but omits socioeconomic adjustment. A future prespecified reduced specification could retain obesity, age, sex, income ratio and a college-degree indicator, with explicit assessment of residual confounding. No reduced model was substituted.

Self-reported diabetes may be misclassified. The study estimates odds ratios, not risk ratios. Timing and causality cannot be inferred from this cross-section.

[All coefficients](regression_results.csv) · [Sensitivity](sensitivity_analysis.csv) · [Diagnostics](regression_validation.md)

CDC codebooks used for coding and upper limits [Demographics](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DEMO_J.htm) and [Diabetes](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DIQ_J.htm).

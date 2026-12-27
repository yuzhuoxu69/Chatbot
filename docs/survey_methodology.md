# NHANES 2017–2018 | Survey methods

## Reproduce

Run `.venv/bin/python src/export_survey_data.py` from the repository root.
The read-only DuckDB export retains the full participant list and joins only
the adult fields needed for analysis. Local files under `data/processed/survey/`
are ignored by Git. The analysis uses R 4.6.2, survey 4.5 and jsonlite 2.0.0.
R reads the sample CSV and JSON analysis specifications. To rerun only the
estimation step after export, use `Rscript R/weighted_descriptive.R data/processed/survey`.
The Python entry point performs independent checks before publishing the CSV and reports.

## Population and weights

The target is the US civilian noninstitutionalized population aged 20+ in this
cycle, subject to the domain and outcome restrictions below. Estimates are crude,
without age standardization or additional item nonresponse adjustment. Age 80
represents 80 or older, so the mean uses the released top-coded measure.

| Full sample design | Two-year weight | Analyses |
| --- | --- | --- |
| Interview | interview_weight (WTINT2YR) | Age and self-reported diabetes overall and by age |
| MEC | exam_weight (WTMEC2YR) | BMI, obesity, diabetes by BMI, HbA1c and its threshold |

Both designs use masked SDMVSTRA and SDMVPSU with nest = TRUE. Nonfinite
or negative weights stop execution. Only positive weights enter each design.
Strata and PSU codes must be positive finite integers. The design starts with
all eligible ages. Survey subset first selects adults, then the target domain
and usable outcome. No databases or source files are changed.

## Domains and missingness

Each group starts with adult membership before weight selection. The CSV
accounts for losses in sequence by weight eligibility, known pregnancy,
unavailable outcomes and excluded questionnaire codes. No imputation is used.
The unweighted comparison uses the exact same domain as its weighted estimate.
Events are unweighted counts. Proportions, their SEs and intervals are stored
as fractions in the CSV. Means retain the original units.

- Self-report uses DIQ010 1 versus 2. Codes 3, 7 and 9 remain separate from nulls.
- BMI analyses remove RIDEXPRG 1 only. Uncertain or unavailable pregnancy status
  remains eligible, so some pregnancies may be unrecognized. BMI groups require
  measured BMI. The group cutoffs and age bands come from the Phase 3 view.
- The high HbA1c domain requires DIQ010 2 and a measured value. The event is
  HbA1c at least 6.5%. A threshold crossing alone cannot establish a diagnosis.

## Variance and warnings

Taylor linearization uses the masked nested PSU design without a finite population
correction. Mean intervals use svymean and a two-sided 95% Student t interval.
For proportions, svyciprop with xlogit transforms the survey mean, uses the
delta-method SE on the log-odds scale, and back-transforms the t limits.
Reported SEs are on the original scale. No regression model is fitted.
Degrees of freedom use degf for each contributing domain (nested PSUs minus
represented strata). The usual value is 15. Underweight diabetes has 13.

A singleton in a full design stops execution. Within domains, the ordinary
linearized variance includes zero contributions from absent PSUs in the full
stratum. No ad hoc singleton adjustment is applied. Single contributing PSUs
are reported explicitly. R warnings remain visible. Review flags are triggered
by n below 30, fewer than 10 events or non-events, df below 8, relative SE
above 30%, a proportion interval wider than 30 percentage points, or a domain
singleton. These are project screening rules, not formal NCHS publication
criteria. A row without flags still requires contextual review. Invalid
intervals or nonfinite estimates stop publication.

## References

- [CDC survey weighting tutorial](https://wwwn.cdc.gov/nchs/nhanes/tutorials/Weighting.aspx)
- [CDC variance estimation tutorial](https://wwwn.cdc.gov/nchs/nhanes/tutorials/VarianceEstimation.aspx)
- [Survey proportion interval methods](https://rdrr.io/cran/survey/man/svyciprop.html)

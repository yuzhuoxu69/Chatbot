# Local NHANES analytics tools

The registry exposes 18 aggregate tools for NHANES 2017–2018. No remote service, credential or network call is needed. Run from the project root with the project Python environment. Fresh calculations also require Rscript, survey and jsonlite.

## Calling convention

```python
from src.tool_registry import REGISTRY, call_tool
from src.tools.visualization_tools import render

response = call_tool("get_weighted_prevalence", {"outcome": "diabetes", "fresh": True})
chart = call_tool("plot_diabetes_by_age", {})
figure = render(chart)
```

Use the name, description and parameters entries in REGISTRY for function definitions. Output and example are local documentation fields. Required parameters have no default. Unknown keys, invalid types, unlisted values and unsupported field/view combinations return success=false with an error. No SQL, path, executable or expression arguments are accepted. The group and missing tools accept age_group, obesity, diagnosed_diabetes, bmi_category, hba1c_category and known_pregnancy only on adult_analysis.

All tools return a JSON-compatible envelope. Data is a list of aggregate records on success. Null is used for unavailable numeric fields. Warnings apply to the requested analysis. Per-row sample sizes and missing counts in metadata follow data order. Database counts are unweighted. Survey proportions are fractions, HbA1c means are percentages and regression results are odds ratios. Do not interpret these as causal effects or odds ratios as risk ratios.

## Sources and reproducibility

- Read-only DuckDB supplies aggregate counts and numeric summaries. Identifiers are allowlisted. Raw participant rows are never returned.
- The default cached path reads immutable Phase 4A and 4B CSV snapshots. These are fixed references, with no automatic invalidation. Choose fresh=true to recompute after changing inputs. Fresh calculations leave the snapshots unchanged.
- Python runs a fixed Rscript entry point without a shell. JSON on stdin selects a predefined batch. Phase 4A uses an isolated temporary sample and specifications from the original exporter. Phase 4B invokes the original preparation and fitting functions. JSON on stdout carries estimates and warnings. R stderr stays in local Python logs. Full-batch alerts appear in metadata.batch_warnings. Only the top-level warnings apply to the selected rows. Both cached and fresh batches undergo domain, denominator and interval checks.
- A 60-second subprocess timeout, failure exit or invalid JSON returns an error without silently substituting cached data. The local registry is a dispatch boundary. It does not implement end-user authentication, rate limits or disclosure control.
- Phase 4A uses full Interview or MEC survey designs before adult subsets. BMI results exclude confirmed pregnancy. Low-weight BMI estimates require caution. Phase 4B uses MEC weights and excludes known pregnancy. Model 3 is limited to two residual df. See [survey methods](survey_methodology.md) and [regression validation](regression_validation.md).
- Run `.venv/bin/python -m src.publish_analytics` to refresh this reference and five self-contained HTML charts. Run `.venv/bin/python -m pytest -q` for validation.

## Function reference

Examples below use real local outputs. Expand a response to inspect its complete JSON.

### get_dataset_summary

List the four source tables and two analytical views.

Rows and columns per relation

No parameters.

```python
call_tool("get_dataset_summary", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_dataset_summary",
  "parameters": {},
  "data": [
    {
      "relation": "adult_analysis",
      "rows": 5569,
      "columns": 25
    },
    {
      "relation": "participant_master",
      "rows": 9254,
      "columns": 19
    },
    {
      "relation": "demographics",
      "rows": 9254,
      "columns": 46
    },
    {
      "relation": "body_measures",
      "rows": 8704,
      "columns": 21
    },
    {
      "relation": "diabetes_questionnaire",
      "rows": 8897,
      "columns": 54
    },
    {
      "relation": "glycohemoglobin",
      "rows": 6401,
      "columns": 2
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "DuckDB read-only",
    "cached": false,
    "units": "records",
    "method": "SQL counts"
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_participant_count

Count participants in a selected view.

Participant count

- `view` (default participant_master) — `adult_analysis`, `participant_master`

```python
call_tool("get_participant_count", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_participant_count",
  "parameters": {
    "view": "participant_master"
  },
  "data": [
    {
      "n": 9254
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "population": "participant_master",
    "method": "Unweighted SQL",
    "sample_size": 9254,
    "missing_observations": null,
    "units": "records",
    "result_source": "DuckDB read-only",
    "cached": false
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_variable_summary

Summarize a numeric field without survey weighting.

Count, missingness, mean, SD and range

- `variable` (required) — `bmi`, `age`, `hba1c`, `weight_kg`, `height_cm`, `poverty_income_ratio`
- `view` (default adult_analysis) — `adult_analysis`, `participant_master`

```python
call_tool("get_variable_summary", {'variable': 'bmi'})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_variable_summary",
  "parameters": {
    "variable": "bmi",
    "view": "adult_analysis"
  },
  "data": [
    {
      "n": 5569,
      "missing": 394,
      "mean": 29.85178743961357,
      "sd": 7.396301807939468,
      "minimum": 14.2,
      "maximum": 86.2
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "population": "adult_analysis",
    "method": "Unweighted SQL",
    "sample_size": 5569,
    "missing_observations": 394,
    "units": "kg/m²",
    "result_source": "DuckDB read-only",
    "cached": false
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_missing_summary

Count nulls, retaining special response codes.

Missing count and fraction

- `variable` (required) — `bmi`, `age`, `hba1c`, `weight_kg`, `height_cm`, `poverty_income_ratio`, `sex`, `race_ethnicity`, `education`, `diabetes_status`, `pregnancy_status`, `interview_weight`, `exam_weight`, `psu`, `strata`, `age_group`, `obesity`, `diagnosed_diabetes`, `bmi_category`, `hba1c_category`, `known_pregnancy`
- `view` (default adult_analysis) — `adult_analysis`, `participant_master`

```python
call_tool("get_missing_summary", {'variable': 'bmi'})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_missing_summary",
  "parameters": {
    "variable": "bmi",
    "view": "adult_analysis"
  },
  "data": [
    {
      "n": 5569,
      "missing": 394,
      "missing_fraction": 0.0707487879332016
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "population": "adult_analysis",
    "method": "Unweighted SQL",
    "sample_size": 5569,
    "missing_observations": 394,
    "units": "kg/m²",
    "result_source": "DuckDB read-only",
    "cached": false
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_group_distribution

Count category membership, including nulls.

Counts including the missing group

- `variable` (required) — `age_group`, `obesity`, `diagnosed_diabetes`, `bmi_category`, `hba1c_category`, `known_pregnancy`, `sex`, `race_ethnicity`, `education`, `diabetes_status`, `pregnancy_status`
- `view` (default adult_analysis) — `adult_analysis`, `participant_master`

```python
call_tool("get_group_distribution", {'variable': 'age_group'})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_group_distribution",
  "parameters": {
    "variable": "age_group",
    "view": "adult_analysis"
  },
  "data": [
    {
      "category": "20–39",
      "n": 1687,
      "is_missing": false
    },
    {
      "category": "40–59",
      "n": 1732,
      "is_missing": false
    },
    {
      "category": "60+",
      "n": 2150,
      "is_missing": false
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "population": "adult_analysis",
    "method": "Unweighted SQL",
    "sample_size": 5569,
    "missing_observations": 0,
    "units": "records",
    "result_source": "DuckDB read-only",
    "cached": false
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_weighted_mean

Estimate age, BMI, BMI by sex or HbA1c in adults.

Weighted and raw means with SE and 95% CI

- `variable` (required) — `bmi`, `age`, `hba1c`, `bmi_by_sex`
- `fresh` (default False) — `False`, `True`

```python
call_tool("get_weighted_mean", {'variable': 'bmi'})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_weighted_mean",
  "parameters": {
    "variable": "bmi",
    "fresh": false
  },
  "data": [
    {
      "analysis": "Mean BMI",
      "group": "All",
      "target_population": "Adults aged 20+  excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "mean",
      "group_n": 5569,
      "weight_excluded": 304,
      "pregnancy_excluded": 55,
      "missing": 90,
      "excluded_codes": 0,
      "excluded": 449,
      "valid_n": 5120,
      "events": null,
      "unweighted": 29.8317773438,
      "weighted": 29.8052290811,
      "se": 0.26954925891,
      "lower": 29.2306984357,
      "upper": 30.3797597266,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "Taylor-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "kg/m²",
    "weight_variable": [
      "exam_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      5120
    ],
    "missing_observations": [
      90
    ]
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_weighted_prevalence

Estimate diabetes, obesity or high HbA1c among DIQ010=2 adults.

Proportion, events, denominator and 95% CI

- `outcome` (required) — `diabetes`, `obesity`, `high_hba1c_without_reported_diabetes`
- `fresh` (default False) — `False`, `True`

```python
call_tool("get_weighted_prevalence", {'outcome': 'diabetes'})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_weighted_prevalence",
  "parameters": {
    "outcome": "diabetes",
    "fresh": false
  },
  "data": [
    {
      "analysis": "Self-reported diabetes",
      "group": "All",
      "target_population": "Adults aged 20+",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 5569,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 176,
      "excluded": 176,
      "valid_n": 5393,
      "events": 876.0,
      "unweighted": 0.162432783238,
      "weighted": 0.117646853511,
      "se": 0.0056607856501,
      "lower": 0.106107017108,
      "upper": 0.130258838578,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "interview_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      5393
    ],
    "missing_observations": [
      0
    ]
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_grouped_prevalence

Return validated prevalence estimates by age or BMI category.

Group estimates and domain warnings

- `analysis` (required) — `diabetes_by_age`, `obesity_by_age`, `diabetes_by_bmi`
- `fresh` (default False) — `False`, `True`

```python
call_tool("get_grouped_prevalence", {'analysis': 'diabetes_by_age'})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_grouped_prevalence",
  "parameters": {
    "analysis": "diabetes_by_age",
    "fresh": false
  },
  "data": [
    {
      "analysis": "Diabetes by age",
      "group": "20–39",
      "target_population": "Adults aged 20+ 20–39",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 1687,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 24,
      "excluded": 24,
      "valid_n": 1663,
      "events": 36.0,
      "unweighted": 0.0216476247745,
      "weighted": 0.0207643046864,
      "se": 0.00384858787976,
      "lower": 0.0139673037982,
      "upper": 0.0307657703298,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by age",
      "group": "40–59",
      "target_population": "Adults aged 20+ 40–59",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 1732,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 55,
      "excluded": 55,
      "valid_n": 1677,
      "events": 228.0,
      "unweighted": 0.13595706619,
      "weighted": 0.115776262597,
      "se": 0.0117103105309,
      "lower": 0.0930570900109,
      "upper": 0.143166563612,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by age",
      "group": "60+",
      "target_population": "Adults aged 20+ 60+",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 2150,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 97,
      "excluded": 97,
      "valid_n": 2053,
      "events": 612.0,
      "unweighted": 0.298100340964,
      "weighted": 0.243071529015,
      "se": 0.0117698224299,
      "lower": 0.218870061962,
      "upper": 0.269027404341,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "interview_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      1663,
      1677,
      2053
    ],
    "missing_observations": [
      0,
      0,
      0
    ]
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_diabetes_by_age

Estimate self-reported diabetes by adult age band.

Three age group estimates

- `fresh` (default False) — `False`, `True`

```python
call_tool("get_diabetes_by_age", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_diabetes_by_age",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "analysis": "Diabetes by age",
      "group": "20–39",
      "target_population": "Adults aged 20+ 20–39",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 1687,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 24,
      "excluded": 24,
      "valid_n": 1663,
      "events": 36.0,
      "unweighted": 0.0216476247745,
      "weighted": 0.0207643046864,
      "se": 0.00384858787976,
      "lower": 0.0139673037982,
      "upper": 0.0307657703298,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by age",
      "group": "40–59",
      "target_population": "Adults aged 20+ 40–59",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 1732,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 55,
      "excluded": 55,
      "valid_n": 1677,
      "events": 228.0,
      "unweighted": 0.13595706619,
      "weighted": 0.115776262597,
      "se": 0.0117103105309,
      "lower": 0.0930570900109,
      "upper": 0.143166563612,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by age",
      "group": "60+",
      "target_population": "Adults aged 20+ 60+",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 2150,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 97,
      "excluded": 97,
      "valid_n": 2053,
      "events": 612.0,
      "unweighted": 0.298100340964,
      "weighted": 0.243071529015,
      "se": 0.0117698224299,
      "lower": 0.218870061962,
      "upper": 0.269027404341,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "interview_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      1663,
      1677,
      2053
    ],
    "missing_observations": [
      0,
      0,
      0
    ]
  },
  "warnings": [],
  "error": null
}
```

</details>

### get_diabetes_by_bmi

Estimate self-reported diabetes by BMI, excluding known pregnancy.

Four BMI category estimates

- `fresh` (default False) — `False`, `True`

```python
call_tool("get_diabetes_by_bmi", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_diabetes_by_bmi",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "analysis": "Diabetes by BMI",
      "group": "Underweight",
      "target_population": "Adults aged 20+ Underweight excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 82,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 1,
      "excluded": 1,
      "valid_n": 81,
      "events": 1.0,
      "unweighted": 0.0123456790123,
      "weighted": 0.0101939581384,
      "se": 0.0105332298773,
      "lower": 0.00107864211192,
      "upper": 0.0894430370816,
      "df": 13,
      "psus": 28,
      "strata": 15,
      "singleton_strata": 2,
      "method": "xlogit-t",
      "warnings": "Single contributing PSU in a domain stratum | Sparse events or non-events | Relative SE above 30%"
    },
    {
      "analysis": "Diabetes by BMI",
      "group": "Normal weight",
      "target_population": "Adults aged 20+ Normal weight excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 1255,
      "weight_excluded": 0,
      "pregnancy_excluded": 9,
      "missing": 0,
      "excluded_codes": 38,
      "excluded": 47,
      "valid_n": 1208,
      "events": 106.0,
      "unweighted": 0.0877483443709,
      "weighted": 0.0453365809199,
      "se": 0.00668997174151,
      "lower": 0.0330315473953,
      "upper": 0.0619319422646,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by BMI",
      "group": "Overweight",
      "target_population": "Adults aged 20+ Overweight excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 1667,
      "weight_excluded": 0,
      "pregnancy_excluded": 17,
      "missing": 0,
      "excluded_codes": 45,
      "excluded": 62,
      "valid_n": 1605,
      "events": 254.0,
      "unweighted": 0.158255451713,
      "weighted": 0.104551472216,
      "se": 0.00861046361893,
      "lower": 0.0875695148606,
      "upper": 0.124377746877,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by BMI",
      "group": "Obesity",
      "target_population": "Adults aged 20+ Obesity excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 2171,
      "weight_excluded": 0,
      "pregnancy_excluded": 29,
      "missing": 0,
      "excluded_codes": 81,
      "excluded": 110,
      "valid_n": 2061,
      "events": 454.0,
      "unweighted": 0.220281416788,
      "weighted": 0.175551939396,
      "se": 0.00955473605639,
      "lower": 0.15610632703,
      "upper": 0.196854780513,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "exam_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      81,
      1208,
      1605,
      2061
    ],
    "missing_observations": [
      0,
      0,
      0,
      0
    ]
  },
  "warnings": [
    "Underweight: Single contributing PSU in a domain stratum | Sparse events or non-events | Relative SE above 30%"
  ],
  "error": null
}
```

</details>

### get_regression_results

Return the obesity odds ratio for self-reported diabetes in one model.

Obesity contrast, adjustment and inference

- `model` (required) — `Model 1`, `Model 2`, `Model 3`
- `fresh` (default False) — `False`, `True`

```python
call_tool("get_regression_results", {'model': 'Model 1'})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_regression_results",
  "parameters": {
    "model": "Model 1",
    "fresh": false
  },
  "data": [
    {
      "model": "Model 1",
      "sample": "Original",
      "n": 4955,
      "events": 815,
      "excluded_from_adults": 614,
      "excluded_from_base": 0,
      "design_df": 15,
      "residual_df": 14,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 0.942702871513816,
      "se": 0.119698571248014,
      "OR": 2.56691007860189,
      "lower": 1.98570689540972,
      "upper": 3.31822756261741,
      "p": 1.64265298871791e-06,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": []
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "regression_results.csv",
    "cached": true,
    "population": "Adults 20+, positive MEC weight, valid BMI and binary self-report, known pregnancy excluded",
    "method": "Survey quasibinomial logit, residual-df t intervals",
    "units": "odds ratio",
    "weight_variable": "exam_weight",
    "sample_size": [
      4955
    ],
    "missing_observations": [
      0
    ],
    "missing_scope": "Additional incomplete covariates after study eligibility"
  },
  "warnings": [],
  "error": null
}
```

</details>

### compare_regression_models

Compare the three original survey logistic models.

Three model-specific obesity contrasts

- `fresh` (default False) — `False`, `True`

```python
call_tool("compare_regression_models", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "compare_regression_models",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "model": "Model 1",
      "sample": "Original",
      "n": 4955,
      "events": 815,
      "excluded_from_adults": 614,
      "excluded_from_base": 0,
      "design_df": 15,
      "residual_df": 14,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 0.942702871513816,
      "se": 0.119698571248014,
      "OR": 2.56691007860189,
      "lower": 1.98570689540972,
      "upper": 3.31822756261741,
      "p": 1.64265298871791e-06,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": []
    },
    {
      "model": "Model 2",
      "sample": "Original",
      "n": 4955,
      "events": 815,
      "excluded_from_adults": 614,
      "excluded_from_base": 0,
      "design_df": 15,
      "residual_df": 12,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.04965077183031,
      "se": 0.130439014193804,
      "OR": 2.85665332003333,
      "lower": 2.14995857436279,
      "upper": 3.79563973379166,
      "p": 3.54058362067599e-06,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex"
      ]
    },
    {
      "model": "Model 3",
      "sample": "Original",
      "n": 4302,
      "events": 705,
      "excluded_from_adults": 1267,
      "excluded_from_base": 653,
      "design_df": 15,
      "residual_df": 2,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.16488703985104,
      "se": 0.132710728264431,
      "OR": 3.2055607621294,
      "lower": 1.81099942720936,
      "upper": 5.67400499708479,
      "p": 0.0127317551315769,
      "converged": true,
      "warnings": "Very low residual df: fragile inference",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex",
        "race_ethnicity",
        "education",
        "poverty_income_ratio"
      ]
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "regression_results.csv",
    "cached": true,
    "population": "Adults 20+, positive MEC weight, valid BMI and binary self-report, known pregnancy excluded",
    "method": "Survey quasibinomial logit, residual-df t intervals",
    "units": "odds ratio",
    "weight_variable": "exam_weight",
    "sample_size": [
      4955,
      4955,
      4302
    ],
    "missing_observations": [
      0,
      0,
      653
    ],
    "missing_scope": "Additional incomplete covariates after study eligibility"
  },
  "warnings": [
    "Model 3: Very low residual df: fragile inference"
  ],
  "error": null
}
```

</details>

### get_sensitivity_analysis

Compare each original fit with the Model 3 complete-case sample.

Original and common sample estimates by model

- `fresh` (default False) — `False`, `True`

```python
call_tool("get_sensitivity_analysis", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "get_sensitivity_analysis",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "model": "Model 1",
      "sample": "Original",
      "n": 4955,
      "events": 815,
      "excluded_from_adults": 614,
      "excluded_from_base": 0,
      "design_df": 15,
      "residual_df": 14,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 0.942702871513816,
      "se": 0.119698571248014,
      "OR": 2.56691007860189,
      "lower": 1.98570689540972,
      "upper": 3.31822756261741,
      "p": 1.64265298871791e-06,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": []
    },
    {
      "model": "Model 1",
      "sample": "Common",
      "n": 4302,
      "events": 705,
      "excluded_from_adults": 1267,
      "excluded_from_base": 653,
      "design_df": 15,
      "residual_df": 14,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.02030601942355,
      "se": 0.112670237207551,
      "OR": 2.77404354529251,
      "lower": 2.17853448148569,
      "upper": 3.53233683312238,
      "p": 3.14520829214506e-07,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": []
    },
    {
      "model": "Model 2",
      "sample": "Original",
      "n": 4955,
      "events": 815,
      "excluded_from_adults": 614,
      "excluded_from_base": 0,
      "design_df": 15,
      "residual_df": 12,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.04965077183031,
      "se": 0.130439014193804,
      "OR": 2.85665332003333,
      "lower": 2.14995857436279,
      "upper": 3.79563973379166,
      "p": 3.54058362067599e-06,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex"
      ]
    },
    {
      "model": "Model 2",
      "sample": "Common",
      "n": 4302,
      "events": 705,
      "excluded_from_adults": 1267,
      "excluded_from_base": 653,
      "design_df": 15,
      "residual_df": 12,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.12889000319187,
      "se": 0.120153374731358,
      "OR": 3.09222223765331,
      "lower": 2.37999476666181,
      "upper": 4.01758798001439,
      "p": 6.9955556524088e-07,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex"
      ]
    },
    {
      "model": "Model 3",
      "sample": "Original",
      "n": 4302,
      "events": 705,
      "excluded_from_adults": 1267,
      "excluded_from_base": 653,
      "design_df": 15,
      "residual_df": 2,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.16488703985104,
      "se": 0.132710728264431,
      "OR": 3.2055607621294,
      "lower": 1.81099942720936,
      "upper": 5.67400499708479,
      "p": 0.0127317551315769,
      "converged": true,
      "warnings": "Very low residual df: fragile inference",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex",
        "race_ethnicity",
        "education",
        "poverty_income_ratio"
      ]
    },
    {
      "model": "Model 3",
      "sample": "Common",
      "n": 4302,
      "events": 705,
      "excluded_from_adults": 1267,
      "excluded_from_base": 653,
      "design_df": 15,
      "residual_df": 2,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.16488703985104,
      "se": 0.132710728264431,
      "OR": 3.2055607621294,
      "lower": 1.81099942720936,
      "upper": 5.67400499708479,
      "p": 0.0127317551315769,
      "converged": true,
      "warnings": "Very low residual df: fragile inference",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex",
        "race_ethnicity",
        "education",
        "poverty_income_ratio"
      ]
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "regression_results.csv",
    "cached": true,
    "population": "Adults 20+, positive MEC weight, valid BMI and binary self-report, known pregnancy excluded",
    "method": "Survey quasibinomial logit, residual-df t intervals",
    "units": "odds ratio",
    "weight_variable": "exam_weight",
    "sample_size": [
      4955,
      4302,
      4955,
      4302,
      4302,
      4302
    ],
    "missing_observations": [
      0,
      653,
      0,
      653,
      653,
      653
    ],
    "missing_scope": "Additional incomplete covariates after study eligibility"
  },
  "warnings": [
    "Model 3: Very low residual df: fragile inference"
  ],
  "error": null
}
```

</details>

### plot_diabetes_by_age

Self-reported diabetes by age. Return the numeric input for a local Plotly figure.

Chart identifier and numeric rows without Plotly objects

- `fresh` (default False) — `False`, `True`

```python
call_tool("plot_diabetes_by_age", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "plot_diabetes_by_age",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "analysis": "Diabetes by age",
      "group": "20–39",
      "target_population": "Adults aged 20+ 20–39",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 1687,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 24,
      "excluded": 24,
      "valid_n": 1663,
      "events": 36.0,
      "unweighted": 0.0216476247745,
      "weighted": 0.0207643046864,
      "se": 0.00384858787976,
      "lower": 0.0139673037982,
      "upper": 0.0307657703298,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by age",
      "group": "40–59",
      "target_population": "Adults aged 20+ 40–59",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 1732,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 55,
      "excluded": 55,
      "valid_n": 1677,
      "events": 228.0,
      "unweighted": 0.13595706619,
      "weighted": 0.115776262597,
      "se": 0.0117103105309,
      "lower": 0.0930570900109,
      "upper": 0.143166563612,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by age",
      "group": "60+",
      "target_population": "Adults aged 20+ 60+",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 2150,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 97,
      "excluded": 97,
      "valid_n": 2053,
      "events": 612.0,
      "unweighted": 0.298100340964,
      "weighted": 0.243071529015,
      "se": 0.0117698224299,
      "lower": 0.218870061962,
      "upper": 0.269027404341,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "interview_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      1663,
      1677,
      2053
    ],
    "missing_observations": [
      0,
      0,
      0
    ],
    "chart": "diabetes_by_age",
    "title": "Self-reported diabetes by age"
  },
  "warnings": [],
  "error": null
}
```

</details>

### plot_obesity_by_age

Obesity by age. Return the numeric input for a local Plotly figure.

Chart identifier and numeric rows without Plotly objects

- `fresh` (default False) — `False`, `True`

```python
call_tool("plot_obesity_by_age", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "plot_obesity_by_age",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "analysis": "Obesity by age",
      "group": "20–39",
      "target_population": "Adults aged 20+ 20–39 excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 1687,
      "weight_excluded": 98,
      "pregnancy_excluded": 51,
      "missing": 15,
      "excluded_codes": 0,
      "excluded": 164,
      "valid_n": 1523,
      "events": 609.0,
      "unweighted": 0.399868680236,
      "weighted": 0.400027202622,
      "se": 0.0261055975094,
      "lower": 0.34588171194,
      "upper": 0.456730460792,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Obesity by age",
      "group": "40–59",
      "target_population": "Adults aged 20+ 40–59 excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 1732,
      "weight_excluded": 74,
      "pregnancy_excluded": 4,
      "missing": 20,
      "excluded_codes": 0,
      "excluded": 98,
      "valid_n": 1634,
      "events": 734.0,
      "unweighted": 0.449204406365,
      "weighted": 0.448250867212,
      "se": 0.0189038920247,
      "lower": 0.40838243816,
      "upper": 0.488795745797,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Obesity by age",
      "group": "60+",
      "target_population": "Adults aged 20+ 60+ excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 2150,
      "weight_excluded": 132,
      "pregnancy_excluded": 0,
      "missing": 55,
      "excluded_codes": 0,
      "excluded": 187,
      "valid_n": 1963,
      "events": 799.0,
      "unweighted": 0.407030056037,
      "weighted": 0.427835013465,
      "se": 0.0247073468151,
      "lower": 0.376173683028,
      "upper": 0.481119365134,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "exam_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      1523,
      1634,
      1963
    ],
    "missing_observations": [
      15,
      20,
      55
    ],
    "chart": "obesity_by_age",
    "title": "Obesity by age"
  },
  "warnings": [],
  "error": null
}
```

</details>

### plot_diabetes_by_bmi

Self-reported diabetes by BMI category. Return the numeric input for a local Plotly figure.

Chart identifier and numeric rows without Plotly objects

- `fresh` (default False) — `False`, `True`

```python
call_tool("plot_diabetes_by_bmi", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "plot_diabetes_by_bmi",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "analysis": "Diabetes by BMI",
      "group": "Underweight",
      "target_population": "Adults aged 20+ Underweight excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 82,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 1,
      "excluded": 1,
      "valid_n": 81,
      "events": 1.0,
      "unweighted": 0.0123456790123,
      "weighted": 0.0101939581384,
      "se": 0.0105332298773,
      "lower": 0.00107864211192,
      "upper": 0.0894430370816,
      "df": 13,
      "psus": 28,
      "strata": 15,
      "singleton_strata": 2,
      "method": "xlogit-t",
      "warnings": "Single contributing PSU in a domain stratum | Sparse events or non-events | Relative SE above 30%"
    },
    {
      "analysis": "Diabetes by BMI",
      "group": "Normal weight",
      "target_population": "Adults aged 20+ Normal weight excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 1255,
      "weight_excluded": 0,
      "pregnancy_excluded": 9,
      "missing": 0,
      "excluded_codes": 38,
      "excluded": 47,
      "valid_n": 1208,
      "events": 106.0,
      "unweighted": 0.0877483443709,
      "weighted": 0.0453365809199,
      "se": 0.00668997174151,
      "lower": 0.0330315473953,
      "upper": 0.0619319422646,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by BMI",
      "group": "Overweight",
      "target_population": "Adults aged 20+ Overweight excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 1667,
      "weight_excluded": 0,
      "pregnancy_excluded": 17,
      "missing": 0,
      "excluded_codes": 45,
      "excluded": 62,
      "valid_n": 1605,
      "events": 254.0,
      "unweighted": 0.158255451713,
      "weighted": 0.104551472216,
      "se": 0.00861046361893,
      "lower": 0.0875695148606,
      "upper": 0.124377746877,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Diabetes by BMI",
      "group": "Obesity",
      "target_population": "Adults aged 20+ Obesity excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 2171,
      "weight_excluded": 0,
      "pregnancy_excluded": 29,
      "missing": 0,
      "excluded_codes": 81,
      "excluded": 110,
      "valid_n": 2061,
      "events": 454.0,
      "unweighted": 0.220281416788,
      "weighted": 0.175551939396,
      "se": 0.00955473605639,
      "lower": 0.15610632703,
      "upper": 0.196854780513,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "exam_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      81,
      1208,
      1605,
      2061
    ],
    "missing_observations": [
      0,
      0,
      0,
      0
    ],
    "chart": "diabetes_by_bmi",
    "title": "Self-reported diabetes by BMI category"
  },
  "warnings": [
    "Underweight: Single contributing PSU in a domain stratum | Sparse events or non-events | Relative SE above 30%"
  ],
  "error": null
}
```

</details>

### plot_weighted_comparison

Survey-weighted and raw adult prevalence. Return the numeric input for a local Plotly figure.

Chart identifier and numeric rows without Plotly objects

- `fresh` (default False) — `False`, `True`

```python
call_tool("plot_weighted_comparison", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "plot_weighted_comparison",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "analysis": "Self-reported diabetes",
      "group": "All",
      "target_population": "Adults aged 20+",
      "design": "Interview",
      "weight": "interview_weight",
      "type": "proportion",
      "group_n": 5569,
      "weight_excluded": 0,
      "pregnancy_excluded": 0,
      "missing": 0,
      "excluded_codes": 176,
      "excluded": 176,
      "valid_n": 5393,
      "events": 876.0,
      "unweighted": 0.162432783238,
      "weighted": 0.117646853511,
      "se": 0.0056607856501,
      "lower": 0.106107017108,
      "upper": 0.130258838578,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    },
    {
      "analysis": "Obesity",
      "group": "All",
      "target_population": "Adults aged 20+  excluding known pregnancy",
      "design": "MEC",
      "weight": "exam_weight",
      "type": "proportion",
      "group_n": 5569,
      "weight_excluded": 304,
      "pregnancy_excluded": 55,
      "missing": 90,
      "excluded_codes": 0,
      "excluded": 449,
      "valid_n": 5120,
      "events": 2142.0,
      "unweighted": 0.418359375,
      "weighted": 0.425087741437,
      "se": 0.0178512210893,
      "lower": 0.387552334994,
      "upper": 0.4635072359,
      "df": 15,
      "psus": 30,
      "strata": 15,
      "singleton_strata": 0,
      "method": "xlogit-t",
      "warnings": "None"
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "weighted_vs_unweighted.csv",
    "cached": true,
    "population": "Adults aged 20+ in specified domains",
    "units": "fraction",
    "weight_variable": [
      "exam_weight",
      "interview_weight"
    ],
    "method": "Taylor linearization with domain t intervals",
    "sample_size": [
      5393,
      5120
    ],
    "missing_observations": [
      0,
      90
    ],
    "chart": "weighted_comparison",
    "title": "Survey-weighted and raw adult prevalence"
  },
  "warnings": [],
  "error": null
}
```

</details>

### plot_regression_forest

Obesity and self-reported diabetes. Return the numeric input for a local Plotly figure.

Chart identifier and numeric rows without Plotly objects

- `fresh` (default False) — `False`, `True`

```python
call_tool("plot_regression_forest", {})
```

<details><summary>Example JSON response</summary>

```json
{
  "success": true,
  "tool_name": "plot_regression_forest",
  "parameters": {
    "fresh": false
  },
  "data": [
    {
      "model": "Model 1",
      "sample": "Original",
      "n": 4955,
      "events": 815,
      "excluded_from_adults": 614,
      "excluded_from_base": 0,
      "design_df": 15,
      "residual_df": 14,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 0.942702871513816,
      "se": 0.119698571248014,
      "OR": 2.56691007860189,
      "lower": 1.98570689540972,
      "upper": 3.31822756261741,
      "p": 1.64265298871791e-06,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": []
    },
    {
      "model": "Model 2",
      "sample": "Original",
      "n": 4955,
      "events": 815,
      "excluded_from_adults": 614,
      "excluded_from_base": 0,
      "design_df": 15,
      "residual_df": 12,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.04965077183031,
      "se": 0.130439014193804,
      "OR": 2.85665332003333,
      "lower": 2.14995857436279,
      "upper": 3.79563973379166,
      "p": 3.54058362067599e-06,
      "converged": true,
      "warnings": "None",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex"
      ]
    },
    {
      "model": "Model 3",
      "sample": "Original",
      "n": 4302,
      "events": 705,
      "excluded_from_adults": 1267,
      "excluded_from_base": 653,
      "design_df": 15,
      "residual_df": 2,
      "term": "obesity",
      "coefficient": "obesityBMI >=30",
      "reference": "BMI <30",
      "beta": 1.16488703985104,
      "se": 0.132710728264431,
      "OR": 3.2055607621294,
      "lower": 1.81099942720936,
      "upper": 5.67400499708479,
      "p": 0.0127317551315769,
      "converged": true,
      "warnings": "Very low residual df: fragile inference",
      "exposure": "obesity",
      "outcome": "diagnosed_diabetes",
      "adjusted_variables": [
        "age_per_10_years",
        "sex",
        "race_ethnicity",
        "education",
        "poverty_income_ratio"
      ]
    }
  ],
  "metadata": {
    "data_source": "NHANES",
    "survey_cycle": "2017-2018",
    "result_source": "regression_results.csv",
    "cached": true,
    "population": "Adults 20+, positive MEC weight, valid BMI and binary self-report, known pregnancy excluded",
    "method": "Survey quasibinomial logit, residual-df t intervals",
    "units": "odds ratio",
    "weight_variable": "exam_weight",
    "sample_size": [
      4955,
      4955,
      4302
    ],
    "missing_observations": [
      0,
      0,
      653
    ],
    "missing_scope": "Additional incomplete covariates after study eligibility",
    "chart": "regression_forest",
    "title": "Obesity and self-reported diabetes"
  },
  "warnings": [
    "Model 3: Very low residual df: fragile inference"
  ],
  "error": null
}
```

</details>

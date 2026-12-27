# Statistical validation | NHANES 2017–2018

## Survey design counts

| design | stage | n | psus | strata | df | singleton_strata |
| --- | --- | --- | --- | --- | --- | --- |
| Interview | Full | 9254 | 30 | 15 | 15 | 0 |
| MEC | Full | 8704 | 30 | 15 | 15 | 0 |
| Interview | Adult | 5569 | 30 | 15 | 15 | 0 |
| MEC | Adult | 5265 | 30 | 15 | 15 | 0 |

## Phase 3 reconciliation

All ten original queries ran read-only. Q numbers identify the original query, with counts pooled for overall proportions. Adult SQL denotes a new aggregate on the unchanged view where no Phase 3 query directly estimated the overall mean. Proportions are fractions. Losses below count only participants previously contributing a usable outcome.

| Analysis | Group | Reference | Old N | Old estimate | Lost to weight | Lost to pregnancy | New N | New estimate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mean age | All | Adult SQL | 5569 | 51.503681 | 0 | 0 | 5569 | 51.503681 |
| Mean BMI | All | Adult SQL | 5175 | 29.851787 | 0 | 55 | 5120 | 29.831777 |
| Mean HbA1c | All | Adult SQL | 5018 | 5.868175 | 0 | 0 | 5018 | 5.868175 |
| Self-reported diabetes | All | Q6 | 5393 | 0.162433 | 0 | 0 | 5393 | 0.162433 |
| Obesity | All | Q8 | 5175 | 0.419517 | 0 | 55 | 5120 | 0.418359 |
| Diabetes by age | 20–39 | Q6 | 1663 | 0.021648 | 0 | 0 | 1663 | 0.021648 |
| Diabetes by age | 40–59 | Q6 | 1677 | 0.135957 | 0 | 0 | 1677 | 0.135957 |
| Diabetes by age | 60+ | Q6 | 2053 | 0.2981 | 0 | 0 | 2053 | 0.2981 |
| Obesity by age | 20–39 | Q8 | 1574 | 0.404066 | 0 | 51 | 1523 | 0.399869 |
| Obesity by age | 40–59 | Q8 | 1638 | 0.449328 | 0 | 4 | 1634 | 0.449204 |
| Obesity by age | 60+ | Q8 | 1963 | 0.40703 | 0 | 0 | 1963 | 0.40703 |
| BMI by sex | Male | Q4 | 2493 | 29.38199 | 0 | 0 | 2493 | 29.38199 |
| BMI by sex | Female | Q4 | 2682 | 30.288479 | 0 | 55 | 2627 | 30.258622 |
| Diabetes by BMI | Underweight | Q9 | 81 | 0.012346 | 0 | 0 | 81 | 0.012346 |
| Diabetes by BMI | Normal weight | Q9 | 1217 | 0.087099 | 0 | 9 | 1208 | 0.087748 |
| Diabetes by BMI | Overweight | Q9 | 1622 | 0.156597 | 0 | 17 | 1605 | 0.158255 |
| Diabetes by BMI | Obesity | Q9 | 2090 | 0.217225 | 0 | 29 | 2061 | 0.220281 |
| HbA1c >=6.5% | DIQ010=2 | Q10 | 4051 | 0.037028 | 0 | 0 | 4051 | 0.037028 |

No previously valid outcome was lost to weight eligibility. For example, the 466 unavailable HbA1c results among adults answering No split into 255 without positive exam weight and 211 missing measurements among eligible adults. BMI exclusions remove 55 known pregnancies, including 29 obesity events. The original Q9 missing-BMI group is outside the four defined BMI categories. No unexplained denominator differences remained.

## Independent checks

Python verified unique IDs, group sizes, event totals, exclusions, design weights, confidence bounds and domain df. It recomputed weighted means and Taylor SEs from DuckDB. For each of 15 strata, the two PSU totals of w(y − estimate)/sum(w) were differenced, counting zero contributions outside the domain. The square root of the sum of squared differences matched R to relative tolerance 1e-10 for all rows. These checks validate implementation, not the reliability of a sparse domain.

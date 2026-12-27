# NHANES 2017–2018 | Raw data profile

Unweighted sample summaries. Each file was read independently with pyreadstat. Only nulls returned by the reader count as missing. No values were recoded or imputed. All percentages use the full source file unless a DEMO_J denominator is specified.

## Record integrity

| File | Rows | Columns | Extra identical rows | Null SEQN | Distinct SEQN | Unique and complete |
| --- | --- | --- | --- | --- | --- | --- |
| DEMO_J | 9254 | 46 | 0 | 0 | 9254 | True |
| BMX_J | 8704 | 21 | 0 | 0 | 8704 | True |
| DIQ_J | 8897 | 54 | 0 | 0 | 8897 | True |
| GHB_J | 6401 | 2 | 0 | 0 | 6401 | True |

Duplicate counts exclude the first occurrence of each identical full row.

## Participant coverage

Coverage is the percentage of distinct non-null DEMO_J identifiers present in each file. Only identifier sets were compared. Component membership does not guarantee a measurement.

| File | DEMO N | File N | Matched | Absent from file | Outside DEMO | Coverage (%) |
| --- | --- | --- | --- | --- | --- | --- |
| DEMO_J | 9254 | 9254 | 9254 | 0 | 0 | 100.00 |
| BMX_J | 9254 | 8704 | 8704 | 550 | 0 | 94.06 |
| DIQ_J | 9254 | 8897 | 8897 | 357 | 0 | 96.14 |
| GHB_J | 9254 | 6401 | 6401 | 2853 | 0 | 69.17 |

### Observed membership checks

These comparisons describe this release only. Positive examination weight is an empirical check.

| File | DEMO condition | Expected N | Expected but absent | Present outside condition |
| --- | --- | --- | --- | --- |
| BMX_J | Positive MEC weight | 8704 | 0 | 0 |
| DIQ_J | Age ≥1 | 8897 | 0 | 0 |
| GHB_J | Age ≥12 and positive MEC weight | 6401 | 0 | 0 |

## Quality findings

- Adult education has 3685 nulls. The missing set differs from the under-20 set by 0 IDs.

- Income-to-poverty ratio is missing for 1231 participants (13.30%). The upper codes represent age 80 or older (427 people) and a ratio of 5 or higher (1208 people).

- Of 699 missing BMI values, 551 belong to children under two and 148 to participants aged two or older. Extreme measurements warrant review before modeling. Magnitude alone does not establish error.

- GHB_J contains 6045 measured HbA1c values and 356 nulls (5.56% of lab records).

- MEC weights include 550 zeros. Interview weights include 0 zeros. Zeros remain numeric. These summaries do not estimate population prevalence.

Questionnaire routing and age restrictions can create structural blanks. Check item eligibility before interpreting high missingness.

BMIHEAD is a head circumference comment field with 0 entries. The actual measurement field BMXHEAD contains 194 values.

### Ten variables with the highest missing percentages

| File | Variable | Missing | Missing (%) |
| --- | --- | --- | --- |
| BMX_J | BMIHEAD | 8704 | 100.00 |
| DIQ_J | DIQ175X | 8895 | 99.98 |
| DIQ_J | DIQ175W | 8892 | 99.94 |
| DIQ_J | DIQ175V | 8883 | 99.84 |
| DIQ_J | DIQ175R | 8878 | 99.79 |
| BMX_J | BMIRECUM | 8680 | 99.72 |
| DIQ_J | DIQ175K | 8868 | 99.67 |
| DIQ_J | DIQ175S | 8860 | 99.58 |
| DIQ_J | DIQ175F | 8859 | 99.57 |
| DIQ_J | DIQ175L | 8826 | 99.20 |

## Core measurements and weights

| Variable | XPT label | Missing (%) | N | Mean | SD | Min | P25 | Median | P75 | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RIDAGEYR | Age in years at screening | 0 (0.00%) | 9254 | 34.33423 | 25.50028 | 0 | 11 | 31 | 58 | 80 |
| WTINT2YR | Full sample 2 year interview weight | 0 (0.00%) | 9254 | 34670.71 | 41356.67 | 2571.069 | 13074.43 | 21098.45 | 36923.32 | 433085 |
| WTMEC2YR | Full sample 2 year MEC exam weight | 0 (0.00%) | 9254 | 34670.71 | 43344 | 0 | 12347.31 | 21059.89 | 37562 | 419762.8 |
| INDFMPIR | Ratio of family income to poverty | 1231 (13.30%) | 8023 | 2.37549 | 1.600291 | 0 | 1.04 | 1.92 | 3.69 | 5 |
| BMXWT | Weight (kg) | 124 (1.42%) | 8580 | 65.13851 | 32.89075 | 3.2 | 43.1 | 67.75 | 85.6 | 242.6 |
| BMXHT | Standing Height (cm) | 688 (7.90%) | 8016 | 156.5934 | 22.25786 | 78.3 | 151.4 | 161.9 | 171.2 | 197.7 |
| BMXBMI | Body Mass Index (kg/m**2) | 699 (8.03%) | 8005 | 26.5775 | 8.260724 | 12.3 | 20.4 | 25.8 | 31.3 | 86.2 |
| LBXGH | Glycohemoglobin (%) | 356 (5.56%) | 6045 | 5.769562 | 1.037838 | 3.8 | 5.2 | 5.5 | 5.9 | 16.2 |

## Core codes and survey design

Code meanings follow the CDC documentation below. Refusal, unknown and borderline responses remain separate numeric codes. Documented categories with zero observations are included.

| Variable | Code | Meaning | N | % of file |
| --- | --- | --- | --- | --- |
| RIAGENDR | 1 | Male | 4557 | 49.24 |
| RIAGENDR | 2 | Female | 4697 | 50.76 |
| RIAGENDR | NA | Missing | 0 | 0.00 |
| RIDRETH3 | 1 | Mexican American | 1367 | 14.77 |
| RIDRETH3 | 2 | Other Hispanic | 820 | 8.86 |
| RIDRETH3 | 3 | Non-Hispanic White | 3150 | 34.04 |
| RIDRETH3 | 4 | Non-Hispanic Black | 2115 | 22.85 |
| RIDRETH3 | 6 | Non-Hispanic Asian | 1168 | 12.62 |
| RIDRETH3 | 7 | Other or multiracial | 634 | 6.85 |
| RIDRETH3 | NA | Missing | 0 | 0.00 |
| DMDEDUC2 | 1 | Below grade 9 | 479 | 5.18 |
| DMDEDUC2 | 2 | Grades 9–11 or grade 12 without diploma | 638 | 6.89 |
| DMDEDUC2 | 3 | High school graduate or equivalent | 1325 | 14.32 |
| DMDEDUC2 | 4 | Some college or associate degree | 1778 | 19.21 |
| DMDEDUC2 | 5 | College graduate or higher | 1336 | 14.44 |
| DMDEDUC2 | 7 | Refused | 2 | 0.02 |
| DMDEDUC2 | 9 | Don't know | 11 | 0.12 |
| DMDEDUC2 | NA | Missing | 3685 | 39.82 |
| SDMVSTRA | 134 | Masked stratum | 510 | 5.51 |
| SDMVSTRA | 135 | Masked stratum | 638 | 6.89 |
| SDMVSTRA | 136 | Masked stratum | 695 | 7.51 |
| SDMVSTRA | 137 | Masked stratum | 554 | 5.99 |
| SDMVSTRA | 138 | Masked stratum | 605 | 6.54 |
| SDMVSTRA | 139 | Masked stratum | 653 | 7.06 |
| SDMVSTRA | 140 | Masked stratum | 612 | 6.61 |
| SDMVSTRA | 141 | Masked stratum | 693 | 7.49 |
| SDMVSTRA | 142 | Masked stratum | 735 | 7.94 |
| SDMVSTRA | 143 | Masked stratum | 551 | 5.95 |
| SDMVSTRA | 144 | Masked stratum | 689 | 7.45 |
| SDMVSTRA | 145 | Masked stratum | 609 | 6.58 |
| SDMVSTRA | 146 | Masked stratum | 604 | 6.53 |
| SDMVSTRA | 147 | Masked stratum | 596 | 6.44 |
| SDMVSTRA | 148 | Masked stratum | 510 | 5.51 |
| SDMVSTRA | NA | Missing | 0 | 0.00 |
| SDMVPSU | 1 | Masked PSU within stratum | 4464 | 48.24 |
| SDMVPSU | 2 | Masked PSU within stratum | 4790 | 51.76 |
| SDMVPSU | NA | Missing | 0 | 0.00 |
| DIQ010 | 1 | Yes | 893 | 10.04 |
| DIQ010 | 2 | No | 7816 | 87.85 |
| DIQ010 | 3 | Borderline | 184 | 2.07 |
| DIQ010 | 7 | Refused | 0 | 0.00 |
| DIQ010 | 9 | Don't know | 4 | 0.04 |
| DIQ010 | NA | Missing | 0 | 0.00 |

## Companion files

[Variable names, labels and types](variable_inventory.csv) · [Missingness](missing_values_summary.csv) · [Coverage](seqn_matching_summary.csv)

CDC codebooks for this cycle [DEMO_J](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DEMO_J.htm) · [BMX_J](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/BMX_J.htm) · [DIQ_J](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DIQ_J.htm) · [GHB_J](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/GHB_J.htm)

## Appendix | All numeric fields

N excludes nulls. SD is the sample standard deviation. Statistics for identifiers and categorical codes are mechanical summaries only.

| File | Variable | N | Mean | SD | Min | P25 | Median | P75 | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEMO_J | SEQN | 9254 | 98329.5 | 2671.544 | 93703 | 96016.25 | 98329.5 | 100642.8 | 102956 |
| DEMO_J | SDDSRVYR | 9254 | 10 | 0 | 10 | 10 | 10 | 10 | 10 |
| DEMO_J | RIDSTATR | 9254 | 1.940566 | 0.2364475 | 1 | 2 | 2 | 2 | 2 |
| DEMO_J | RIAGENDR | 9254 | 1.507564 | 0.4999698 | 1 | 1 | 2 | 2 | 2 |
| DEMO_J | RIDAGEYR | 9254 | 34.33423 | 25.50028 | 0 | 11 | 31 | 58 | 80 |
| DEMO_J | RIDAGEMN | 597 | 10.43719 | 7.09297 | 0 | 4 | 10 | 17 | 24 |
| DEMO_J | RIDRETH1 | 9254 | 3.233953 | 1.27765 | 1 | 3 | 3 | 4 | 5 |
| DEMO_J | RIDRETH3 | 9254 | 3.49719 | 1.700961 | 1 | 3 | 3 | 4 | 7 |
| DEMO_J | RIDEXMON | 8704 | 1.517348 | 0.4997277 | 1 | 1 | 2 | 2 | 2 |
| DEMO_J | RIDEXAGM | 3433 | 107.4757 | 70.61824 | 0 | 43 | 106 | 166 | 239 |
| DEMO_J | DMQMILIZ | 6004 | 1.909394 | 0.3189579 | 1 | 2 | 2 | 2 | 9 |
| DEMO_J | DMQADFC | 561 | 1.484848 | 0.5511696 | 1 | 1 | 1 | 2 | 7 |
| DEMO_J | DMDBORN4 | 9254 | 1.237519 | 1.56221 | 1 | 1 | 1 | 1 | 99 |
| DEMO_J | DMDCITZN | 9251 | 1.118582 | 0.4667213 | 1 | 1 | 1 | 1 | 9 |
| DEMO_J | DMDYRSUS | 1948 | 9.283881 | 18.63313 | 1 | 3 | 6 | 7 | 99 |
| DEMO_J | DMDEDUC3 | 2306 | 6.349523 | 5.843226 | 0 | 3 | 6 | 9 | 66 |
| DEMO_J | DMDEDUC2 | 5569 | 3.525768 | 1.240231 | 1 | 3 | 4 | 4 | 9 |
| DEMO_J | DMDMARTL | 5569 | 2.688813 | 3.073212 | 1 | 1 | 2 | 5 | 77 |
| DEMO_J | RIDEXPRG | 1110 | 2.030631 | 0.3590371 | 1 | 2 | 2 | 2 | 3 |
| DEMO_J | SIALANG | 9254 | 1.103631 | 0.3047975 | 1 | 1 | 1 | 1 | 2 |
| DEMO_J | SIAPROXY | 9254 | 1.655608 | 0.4751952 | 1 | 1 | 2 | 2 | 2 |
| DEMO_J | SIAINTRP | 9254 | 1.96877 | 0.1739474 | 1 | 2 | 2 | 2 | 2 |
| DEMO_J | FIALANG | 8780 | 1.095558 | 0.294001 | 1 | 1 | 1 | 1 | 2 |
| DEMO_J | FIAPROXY | 8780 | 1.998064 | 0.04396237 | 1 | 2 | 2 | 2 | 2 |
| DEMO_J | FIAINTRP | 8780 | 1.972779 | 0.162736 | 1 | 2 | 2 | 2 | 2 |
| DEMO_J | MIALANG | 6684 | 1.072113 | 0.2586935 | 1 | 1 | 1 | 1 | 2 |
| DEMO_J | MIAPROXY | 6684 | 1.992519 | 0.08617252 | 1 | 2 | 2 | 2 | 2 |
| DEMO_J | MIAINTRP | 6684 | 1.978157 | 0.1461823 | 1 | 2 | 2 | 2 | 2 |
| DEMO_J | AIALANGA | 4977 | 1.125779 | 0.3770077 | 1 | 1 | 1 | 1 | 3 |
| DEMO_J | DMDHHSIZ | 9254 | 3.717419 | 1.712127 | 1 | 2 | 4 | 5 | 7 |
| DEMO_J | DMDFMSIZ | 9254 | 3.592609 | 1.758527 | 1 | 2 | 4 | 5 | 7 |
| DEMO_J | DMDHHSZA | 9254 | 0.498163 | 0.8038778 | 0 | 0 | 0 | 1 | 3 |
| DEMO_J | DMDHHSZB | 9254 | 0.8786471 | 1.061327 | 0 | 0 | 0 | 2 | 3 |
| DEMO_J | DMDHHSZE | 9254 | 0.4907067 | 0.7553048 | 0 | 0 | 0 | 1 | 3 |
| DEMO_J | DMDHRGND | 9254 | 1.499784 | 0.500027 | 1 | 1 | 1 | 2 | 2 |
| DEMO_J | DMDHRAGZ | 9254 | 2.860061 | 0.810059 | 1 | 2 | 3 | 4 | 4 |
| DEMO_J | DMDHREDZ | 8764 | 2.050776 | 0.6528062 | 1 | 2 | 2 | 2 | 3 |
| DEMO_J | DMDHRMAZ | 9063 | 1.472691 | 0.7211677 | 1 | 1 | 1 | 2 | 3 |
| DEMO_J | DMDHSEDZ | 4751 | 2.110714 | 0.688517 | 1 | 2 | 2 | 3 | 3 |
| DEMO_J | WTINT2YR | 9254 | 34670.71 | 41356.67 | 2571.069 | 13074.43 | 21098.45 | 36923.32 | 433085 |
| DEMO_J | WTMEC2YR | 9254 | 34670.71 | 43344 | 0 | 12347.31 | 21059.89 | 37562 | 419762.8 |
| DEMO_J | SDMVPSU | 9254 | 1.517614 | 0.4997167 | 1 | 1 | 2 | 2 | 2 |
| DEMO_J | SDMVSTRA | 9254 | 140.9659 | 4.200801 | 134 | 137 | 141 | 145 | 148 |
| DEMO_J | INDHHIN2 | 8763 | 12.50006 | 17.30757 | 1 | 6 | 8 | 14 | 99 |
| DEMO_J | INDFMIN2 | 8780 | 12.20251 | 17.15529 | 1 | 6 | 8 | 14 | 99 |
| DEMO_J | INDFMPIR | 8023 | 2.37549 | 1.600291 | 0 | 1.04 | 1.92 | 3.69 | 5 |
| BMX_J | SEQN | 8704 | 98315.45 | 2669.113 | 93703 | 96000.75 | 98308.5 | 100625.2 | 102956 |
| BMX_J | BMDSTATS | 8704 | 1.1358 | 0.5061366 | 1 | 1 | 1 | 1 | 4 |
| BMX_J | BMXWT | 8580 | 65.13851 | 32.89075 | 3.2 | 43.1 | 67.75 | 85.6 | 242.6 |
| BMX_J | BMIWT | 416 | 3.002404 | 0.401796 | 1 | 3 | 3 | 3 | 4 |
| BMX_J | BMXRECUM | 894 | 81.08926 | 14.48576 | 49.1 | 69.9 | 82 | 92.7 | 111.3 |
| BMX_J | BMIRECUM | 24 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| BMX_J | BMXHEAD | 194 | 40.93247 | 2.635062 | 32.4 | 38.925 | 41.05 | 42.7 | 47.9 |
| BMX_J | BMIHEAD | 0 | — | — | — | — | — | — | — |
| BMX_J | BMXHT | 8016 | 156.5934 | 22.25786 | 78.3 | 151.4 | 161.9 | 171.2 | 197.7 |
| BMX_J | BMIHT | 99 | 2.353535 | 0.9401816 | 1 | 1 | 3 | 3 | 3 |
| BMX_J | BMXBMI | 8005 | 26.5775 | 8.260724 | 12.3 | 20.4 | 25.8 | 31.3 | 86.2 |
| BMX_J | BMXLEG | 6703 | 38.64398 | 4.158013 | 24.8 | 35.8 | 38.8 | 41.5 | 55 |
| BMX_J | BMILEG | 334 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| BMX_J | BMXARML | 8177 | 33.668 | 7.229185 | 9.4 | 32 | 35.8 | 38.4 | 49.9 |
| BMX_J | BMIARML | 347 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| BMX_J | BMXARMC | 8173 | 29.19359 | 7.970648 | 11.2 | 23.8 | 30.1 | 34.7 | 56.3 |
| BMX_J | BMIARMC | 350 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| BMX_J | BMXWAIST | 7601 | 89.92885 | 22.80509 | 40 | 73.9 | 91.2 | 105.3 | 169.5 |
| BMX_J | BMIWAIST | 437 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| BMX_J | BMXHIP | 6039 | 105.2819 | 14.84819 | 66.6 | 95.2 | 103.1 | 112.7 | 179 |
| BMX_J | BMIHIP | 270 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| DIQ_J | SEQN | 8897 | 98333.86 | 2671.897 | 93703 | 96017 | 98348 | 100645 | 102956 |
| DIQ_J | DIQ010 | 8897 | 1.923457 | 0.3704573 | 1 | 2 | 2 | 2 | 9 |
| DIQ_J | DID040 | 892 | 61.16704 | 103.0452 | 1 | 40.75 | 50 | 60 | 999 |
| DIQ_J | DIQ160 | 5694 | 1.904988 | 0.4058241 | 1 | 2 | 2 | 2 | 9 |
| DIQ_J | DIQ170 | 5876 | 1.858918 | 0.5322042 | 1 | 2 | 2 | 2 | 9 |
| DIQ_J | DIQ172 | 5876 | 1.818074 | 0.903753 | 1 | 1 | 2 | 2 | 9 |
| DIQ_J | DIQ175A | 1145 | 10.15546 | 3.718026 | 10 | 10 | 10 | 10 | 99 |
| DIQ_J | DIQ175B | 657 | 11 | 0 | 11 | 11 | 11 | 11 | 11 |
| DIQ_J | DIQ175C | 217 | 12 | 0 | 12 | 12 | 12 | 12 | 12 |
| DIQ_J | DIQ175D | 488 | 13 | 0 | 13 | 13 | 13 | 13 | 13 |
| DIQ_J | DIQ175E | 177 | 14 | 0 | 14 | 14 | 14 | 14 | 14 |
| DIQ_J | DIQ175F | 38 | 15 | 0 | 15 | 15 | 15 | 15 | 15 |
| DIQ_J | DIQ175G | 318 | 16 | 0 | 16 | 16 | 16 | 16 | 16 |
| DIQ_J | DIQ175H | 291 | 17 | 0 | 17 | 17 | 17 | 17 | 17 |
| DIQ_J | DIQ175I | 76 | 18 | 0 | 18 | 18 | 18 | 18 | 18 |
| DIQ_J | DIQ175J | 163 | 19 | 0 | 19 | 19 | 19 | 19 | 19 |
| DIQ_J | DIQ175K | 29 | 20 | 0 | 20 | 20 | 20 | 20 | 20 |
| DIQ_J | DIQ175L | 71 | 21 | 0 | 21 | 21 | 21 | 21 | 21 |
| DIQ_J | DIQ175M | 155 | 22 | 0 | 22 | 22 | 22 | 22 | 22 |
| DIQ_J | DIQ175N | 113 | 23 | 0 | 23 | 23 | 23 | 23 | 23 |
| DIQ_J | DIQ175O | 167 | 24 | 0 | 24 | 24 | 24 | 24 | 24 |
| DIQ_J | DIQ175P | 143 | 25 | 0 | 25 | 25 | 25 | 25 | 25 |
| DIQ_J | DIQ175Q | 172 | 26 | 0 | 26 | 26 | 26 | 26 | 26 |
| DIQ_J | DIQ175R | 19 | 27 | 0 | 27 | 27 | 27 | 27 | 27 |
| DIQ_J | DIQ175S | 37 | 28 | 0 | 28 | 28 | 28 | 28 | 28 |
| DIQ_J | DIQ175T | 116 | 29 | 0 | 29 | 29 | 29 | 29 | 29 |
| DIQ_J | DIQ175U | 113 | 30 | 0 | 30 | 30 | 30 | 30 | 30 |
| DIQ_J | DIQ175V | 14 | 31 | 0 | 31 | 31 | 31 | 31 | 31 |
| DIQ_J | DIQ175W | 5 | 32 | 0 | 32 | 32 | 32 | 32 | 32 |
| DIQ_J | DIQ175X | 2 | 33 | 0 | 33 | 33 | 33 | 33 | 33 |
| DIQ_J | DIQ180 | 5876 | 1.75936 | 1.379715 | 1 | 1 | 2 | 2 | 9 |
| DIQ_J | DIQ050 | 8897 | 1.972238 | 0.1824539 | 1 | 2 | 2 | 2 | 9 |
| DIQ_J | DID060 | 254 | 35.83465 | 138.0664 | 1 | 3 | 6 | 15 | 999 |
| DIQ_J | DIQ060U | 245 | 1.853061 | 0.3547696 | 1 | 2 | 2 | 2 | 2 |
| DIQ_J | DIQ070 | 1674 | 1.580048 | 0.55739 | 1 | 1 | 2 | 2 | 9 |
| DIQ_J | DIQ230 | 892 | 3.382287 | 1.755108 | 1 | 1 | 4 | 5 | 9 |
| DIQ_J | DIQ240 | 892 | 1.229821 | 0.4899515 | 1 | 1 | 1 | 1 | 9 |
| DIQ_J | DID250 | 694 | 47.17723 | 656.2103 | 0 | 2 | 3 | 4 | 9999 |
| DIQ_J | DID260 | 893 | 4.041433 | 47.22546 | 0 | 1 | 1 | 2 | 999 |
| DIQ_J | DIQ260U | 713 | 1.587658 | 0.8403211 | 1 | 1 | 1 | 2 | 4 |
| DIQ_J | DIQ275 | 892 | 1.442825 | 1.584183 | 1 | 1 | 1 | 1 | 9 |
| DIQ_J | DIQ280 | 747 | 347.8179 | 470.8017 | 2.3 | 6.7 | 7.9 | 999 | 999 |
| DIQ_J | DIQ291 | 749 | 15.18291 | 32.62377 | 1 | 1 | 2 | 6 | 99 |
| DIQ_J | DIQ300S | 884 | 3245.503 | 4581.625 | 58 | 121 | 136.5 | 9999 | 9999 |
| DIQ_J | DIQ300D | 884 | 3382.943 | 4675.411 | 30 | 72 | 81.5 | 9999 | 9999 |
| DIQ_J | DID310S | 886 | 4466.421 | 4061.872 | 72 | 120 | 6666 | 6666 | 9999 |
| DIQ_J | DID310D | 886 | 4667.26 | 4107.657 | 30 | 80 | 6666 | 6666 | 9999 |
| DIQ_J | DID320 | 885 | 8101.992 | 3675.1 | 8 | 9999 | 9999 | 9999 | 9999 |
| DIQ_J | DID330 | 831 | 7652.306 | 3176.417 | 15 | 6666 | 9999 | 9999 | 9999 |
| DIQ_J | DID341 | 882 | 81.84921 | 887.5388 | 0 | 0 | 2 | 3 | 9999 |
| DIQ_J | DID350 | 882 | 23.9966 | 475.8125 | 0 | 1 | 1 | 1 | 9999 |
| DIQ_J | DIQ350U | 712 | 1.561798 | 0.8141513 | 1 | 1 | 1 | 2 | 4 |
| DIQ_J | DIQ360 | 885 | 2.572881 | 1.255102 | 1 | 2 | 2 | 3 | 9 |
| DIQ_J | DIQ080 | 885 | 1.865537 | 0.7894947 | 1 | 2 | 2 | 2 | 9 |
| GHB_J | SEQN | 6401 | 98293.35 | 2685.012 | 93705 | 95962 | 98284 | 100623 | 102956 |
| GHB_J | LBXGH | 6045 | 5.769562 | 1.037838 | 3.8 | 5.2 | 5.5 | 5.9 | 16.2 |

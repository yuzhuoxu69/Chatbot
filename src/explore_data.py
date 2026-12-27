"""Profile NHANES 2017–2018 XPT files without joining or transforming records."""
from pathlib import Path

import pandas as pd
import pyreadstat

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FILES = ("DEMO_J", "BMX_J", "DIQ_J", "GHB_J")
CORE = {
    "DEMO_J": "RIDAGEYR RIAGENDR RIDRETH3 DMDEDUC2 INDFMPIR WTINT2YR WTMEC2YR SDMVSTRA SDMVPSU",
    "BMX_J": "BMXBMI BMXWT BMXHT",
    "DIQ_J": "DIQ010",
    "GHB_J": "LBXGH",
}
CODES = {
    "RIAGENDR": {1: "Male", 2: "Female"},
    "RIDRETH3": {1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White",
                 4: "Non-Hispanic Black", 6: "Non-Hispanic Asian", 7: "Other or multiracial"},
    "DMDEDUC2": {1: "Below grade 9", 2: "Grades 9–11 or grade 12 without diploma",
                 3: "High school graduate or equivalent", 4: "Some college or associate degree",
                 5: "College graduate or higher", 7: "Refused", 9: "Don't know"},
    "DIQ010": {1: "Yes", 2: "No", 3: "Borderline", 7: "Refused", 9: "Don't know"},
    "SDMVSTRA": {i: "Masked stratum" for i in range(134, 149)},
    "SDMVPSU": {1: "Masked PSU within stratum", 2: "Masked PSU within stratum"},
}


def table(headers, rows):
    def line(values):
        return "| " + " | ".join(str(v).replace("|", r"\|") for v in values) + " |"
    return "\n".join([line(headers), line(["---"] * len(headers)), *map(line, rows)])


def main():
    DOCS.mkdir(exist_ok=True)
    inventory, missing, overview, matches, frequencies = [], [], [], [], []
    statistics, core_stats, ids, frames = [], [], {}, {}
    for name in FILES:
        frame, meta = pyreadstat.read_xport(ROOT / "data/raw" / f"{name}.xpt")
        frames[name] = frame
        key = frame.SEQN
        ids[name] = set(key.dropna())
        overview.append([name, *frame.shape, frame.duplicated().sum(), key.isna().sum(),
                         key.nunique(), key.is_unique and key.notna().all()])
        stats = frame.describe().T
        for column, series in frame.items():
            label = meta.column_names_to_labels[column]
            inventory.append([name, column, label, meta.readstat_variable_types[column],
                              str(series.dtype), series.nunique()])
            count = series.isna().sum()
            missing.append([name, column, len(series), series.count(), count, 100 * count / len(series)])
            if column in stats.index:
                values = stats.loc[column]
                row = [name, column, int(values["count"]),
                       *(f"{v:.7g}" if pd.notna(v) else "—" for v in values.iloc[1:])]
                statistics.append(row)
                if column in CORE[name].split() and column not in CODES:
                    core_stats.append([column, label, f"{count} ({100*count/len(series):.2f}%)", *row[2:]])
        for column in CORE[name].split():
            series = frame[column]
            if column in CODES:
                counts = series.value_counts()
                for code in sorted(set(counts.index) | set(CODES[column])):
                    total = counts.get(code, 0)
                    frequencies.append([column, f"{code:g}", CODES[column].get(code, "Unexpected code"),
                                        total, f"{100*total/len(series):.2f}"])
                frequencies.append([column, "NA", "Missing", series.isna().sum(),
                                    f"{100*series.isna().mean():.2f}"])

    demo = frames["DEMO_J"]
    base = ids["DEMO_J"]
    positive = demo.WTMEC2YR > 0
    rules = {
        "BMX_J": ("Positive MEC weight", positive),
        "DIQ_J": ("Age ≥1", demo.RIDAGEYR >= 1),
        "GHB_J": ("Age ≥12 and positive MEC weight", (demo.RIDAGEYR >= 12) & positive),
    }
    checks = []
    for name, keys in ids.items():
        matched = len(base & keys)
        matches.append([name, len(base), len(keys), matched, len(base - keys),
                        len(keys - base), 100 * matched / len(base)])
        if name in rules:
            rule, mask = rules[name]
            expected = set(demo.SEQN[mask])
            checks.append([name, rule, len(expected), len(expected - keys), len(keys - expected)])

    for filename, rows, fields in [
        ("variable_inventory", inventory, "dataset variable label readstat_type pandas_dtype unique_nonmissing"),
        ("missing_values_summary", missing, "dataset variable rows nonmissing missing missing_pct"),
        ("seqn_matching_summary", matches, "dataset demo_unique dataset_unique matched demo_unmatched outside_demo match_pct"),
    ]:
        pd.DataFrame(rows, columns=fields.split()).to_csv(
            DOCS / f"{filename}.csv", index=False, float_format="%.6f")

    def missing_ids(name, column):
        frame = frames[name]
        return set(frame.SEQN[frame[column].isna()])

    bmi = missing_ids("BMX_J", "BMXBMI")
    young = set(demo.SEQN[demo.RIDAGEYR < 2])
    education = missing_ids("DEMO_J", "DMDEDUC2")
    minors = set(demo.SEQN[demo.RIDAGEYR < 20])
    gh = frames["GHB_J"].LBXGH
    headers = ["N", "Mean", "SD", "Min", "P25", "Median", "P75", "Max"]
    report = [
        "# NHANES 2017–2018 | Raw data profile",
        "Unweighted sample summaries. Each file was read independently with pyreadstat. "
        "Only nulls returned by the reader count as missing. No values were recoded or imputed. "
        "All percentages use the full source file unless a DEMO_J denominator is specified.",
        "## Record integrity",
        table(["File", "Rows", "Columns", "Extra identical rows", "Null SEQN", "Distinct SEQN", "Unique and complete"], overview),
        "Duplicate counts exclude the first occurrence of each identical full row.",
        "## Participant coverage",
        "Coverage is the percentage of distinct non-null DEMO_J identifiers present in each file. "
        "Only identifier sets were compared. Component membership does not guarantee a measurement.",
        table(["File", "DEMO N", "File N", "Matched", "Absent from file", "Outside DEMO", "Coverage (%)"],
              [[*r[:-1], f"{r[-1]:.2f}"] for r in matches]),
        "### Observed membership checks",
        "These comparisons describe this release only. Positive examination weight is an empirical check.",
        table(["File", "DEMO condition", "Expected N", "Expected but absent", "Present outside condition"], checks),
        "## Quality findings",
        f"- Adult education has {len(education)} nulls. The missing set differs from the under-20 set by {len(education ^ minors)} IDs.",
        f"- Income-to-poverty ratio is missing for {demo.INDFMPIR.isna().sum()} participants ({demo.INDFMPIR.isna().mean():.2%}). "
        f"The upper codes represent age 80 or older ({demo.RIDAGEYR.eq(80).sum()} people) and a ratio of 5 or higher ({demo.INDFMPIR.eq(5).sum()} people).",
        f"- Of {len(bmi)} missing BMI values, {len(bmi & young)} belong to children under two and {len(bmi - young)} to participants aged two or older. "
        "Extreme measurements warrant review before modeling. Magnitude alone does not establish error.",
        f"- GHB_J contains {gh.count()} measured HbA1c values and {gh.isna().sum()} nulls ({gh.isna().mean():.2%} of lab records).",
        f"- MEC weights include {demo.WTMEC2YR.eq(0).sum()} zeros. Interview weights include {demo.WTINT2YR.eq(0).sum()} zeros. "
        "Zeros remain numeric. These summaries do not estimate population prevalence.",
        "Questionnaire routing and age restrictions can create structural blanks. Check item eligibility before interpreting high missingness.",
        f"BMIHEAD is a head circumference comment field with {frames['BMX_J'].BMIHEAD.count()} entries. "
        f"The actual measurement field BMXHEAD contains {frames['BMX_J'].BMXHEAD.count()} values.",
        "### Ten variables with the highest missing percentages",
        table(["File", "Variable", "Missing", "Missing (%)"],
              [[r[0], r[1], r[4], f"{r[5]:.2f}"] for r in sorted(missing, key=lambda r: -r[5])[:10]]),
        "## Core measurements and weights",
        table(["Variable", "XPT label", "Missing (%)", *headers], core_stats),
        "## Core codes and survey design",
        "Code meanings follow the CDC documentation below. Refusal, unknown and borderline responses remain separate numeric codes. "
        "Documented categories with zero observations are included.",
        table(["Variable", "Code", "Meaning", "N", "% of file"], frequencies),
        "## Companion files",
        "[Variable names, labels and types](variable_inventory.csv) · [Missingness](missing_values_summary.csv) · [Coverage](seqn_matching_summary.csv)",
        "CDC codebooks for this cycle " + " · ".join(
            f"[{n}](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/{n}.htm)" for n in FILES),
        "## Appendix | All numeric fields",
        "N excludes nulls. SD is the sample standard deviation. Statistics for identifiers and categorical codes are mechanical summaries only.",
        table(["File", "Variable", *headers], statistics),
    ]
    (DOCS / "data_profiling_report.md").write_text("\n\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

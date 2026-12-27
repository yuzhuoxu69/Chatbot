"""Unweighted, aggregate-only access to validated views."""
from ..r_bridge import read_database
from .core import register

VIEWS = ("adult_analysis", "participant_master")
FIELDS = ("bmi", "age", "hba1c", "weight_kg", "height_cm", "poverty_income_ratio",
          "sex", "race_ethnicity", "education", "diabetes_status", "pregnancy_status",
          "interview_weight", "exam_weight", "psu", "strata")
ADULT = ("age_group", "obesity", "diagnosed_diabetes", "bmi_category", "hba1c_category", "known_pregnancy")
GROUPS = ADULT + FIELDS[6:11]
UNITS = dict(age="years", bmi="kg/m²", hba1c="%", weight_kg="kg", height_cm="cm",
             poverty_income_ratio="ratio", interview_weight="weight", exam_weight="weight")


def _query(view, fields, variable=None, group=False):
    if view not in VIEWS or (variable and variable not in FIELDS + (ADULT if view == VIEWS[0] else ())):
        raise ValueError("Field unavailable for this view")
    with read_database() as db:
        sql = f"SELECT {fields} FROM {view}" + (" GROUP BY 1 ORDER BY 1 NULLS LAST" if group else "")
        rows = db.execute(sql).df().to_dict("records")
    n = sum(r["n"] for r in rows)
    return rows, dict(population=view, method="Unweighted SQL", sample_size=n,
                      missing_observations=rows[0].get("missing") if not group else
                      sum(r["n"] for r in rows if r["is_missing"]),
                      units=UNITS.get(variable, "records" if group or not variable else "code"),
                      result_source="DuckDB read-only", cached=False)


@register("Rows and columns per relation")
def get_dataset_summary():
    """List the four source tables and two analytical views."""
    names = VIEWS + ("demographics", "body_measures", "diabetes_questionnaire", "glycohemoglobin")
    with read_database() as db:
        rows = [dict(relation=t, rows=db.execute(f"SELECT count(*) FROM {t}").fetchone()[0],
                     columns=db.execute("SELECT count(*) FROM information_schema.columns WHERE table_name=?",
                                        [t]).fetchone()[0]) for t in names]
    return rows, dict(result_source="DuckDB read-only", cached=False, units="records", method="SQL counts")


@register("Participant count", view=VIEWS)
def get_participant_count(view="participant_master"):
    """Count participants in a selected view."""
    return _query(view, "count(*) AS n")


@register("Count, missingness, mean, SD and range", variable=FIELDS[:6], view=VIEWS)
def get_variable_summary(variable, view="adult_analysis"):
    """Summarize a numeric field without survey weighting."""
    return _query(view, f"count(*) n, count(*)-count({variable}) missing, avg({variable}) AS mean, "
                       f"stddev_samp({variable}) sd, min({variable}) AS minimum, max({variable}) AS maximum", variable)


@register("Missing count and fraction", variable=FIELDS + ADULT, view=VIEWS)
def get_missing_summary(variable, view="adult_analysis"):
    """Count nulls, retaining special response codes."""
    return _query(view, f"count(*) n, count(*)-count({variable}) missing, "
                       f"1-count({variable})/count(*) AS missing_fraction", variable)


@register("Counts including the missing group", variable=GROUPS, view=VIEWS)
def get_group_distribution(variable, view="adult_analysis"):
    """Count category membership, including nulls."""
    return _query(view, f"{variable} AS category, count(*) n, first({variable} IS NULL) is_missing", variable, True)

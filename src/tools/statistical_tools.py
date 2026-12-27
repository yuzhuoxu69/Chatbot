"""Phase 4A domains with unchanged survey rules."""
from ..r_bridge import load_results
from .core import register, FRESH

MEANS = {"bmi": "Mean BMI", "age": "Mean age", "hba1c": "Mean HbA1c", "bmi_by_sex": "BMI by sex"}
PROPS = {"diabetes": "Self-reported diabetes", "obesity": "Obesity",
         "high_hba1c_without_reported_diabetes": "HbA1c >=6.5%"}
GROUPED = {"diabetes_by_age": "Diabetes by age", "obesity_by_age": "Obesity by age",
           "diabetes_by_bmi": "Diabetes by BMI"}


def select(names, fresh, units="fraction"):
    rows, meta = load_results("survey", fresh)
    data = [r for r in rows if r["analysis"] in names]
    if set(names) != {r["analysis"] for r in data}:
        raise ValueError("Incomplete survey results")
    meta.update(population="Adults aged 20+ in specified domains", units=units,
                weight_variable=sorted({r["weight"] for r in data}),
                method="Taylor linearization with domain t intervals",
                sample_size=[r["valid_n"] for r in data], missing_observations=[r["missing"] for r in data])
    return data, meta, [r["group"] + ": " + r["warnings"] for r in data if r["warnings"] != "None"]


@register("Weighted and raw means with SE and 95% CI", variable=MEANS, fresh=FRESH)
def get_weighted_mean(variable, fresh=False):
    """Estimate age, BMI, BMI by sex or HbA1c in adults."""
    return select([MEANS[variable]], fresh, {"age": "years", "hba1c": "%"}.get(variable, "kg/m²"))


@register("Proportion, events, denominator and 95% CI", outcome=PROPS, fresh=FRESH)
def get_weighted_prevalence(outcome, fresh=False):
    """Estimate diabetes, obesity or high HbA1c among DIQ010=2 adults."""
    return select([PROPS[outcome]], fresh)


@register("Group estimates and domain warnings", analysis=GROUPED, fresh=FRESH)
def get_grouped_prevalence(analysis, fresh=False):
    """Return validated prevalence estimates by age or BMI category."""
    return select([GROUPED[analysis]], fresh)


@register("Three age group estimates", fresh=FRESH)
def get_diabetes_by_age(fresh=False):
    """Estimate self-reported diabetes by adult age band."""
    return select(["Diabetes by age"], fresh)


@register("Four BMI category estimates", fresh=FRESH)
def get_diabetes_by_bmi(fresh=False):
    """Estimate self-reported diabetes by BMI, excluding known pregnancy."""
    return select(["Diabetes by BMI"], fresh)

"""Phase 4B obesity contrasts and common-sample comparisons."""
from ..r_bridge import load_results
from .core import FRESH, register

MODELS = ("Model 1", "Model 2", "Model 3")


def contrasts(models, fresh, sensitivity=False):
    rows, meta = load_results("regression", fresh)
    data = []
    for model in models:
        for sample in (("Original", "Common") if sensitivity else ("Original",)):
            source = "Original" if model == "Model 3" else sample
            fit = [r for r in rows if r["model"] == model and r["sample"] == source]
            exposure, = [r for r in fit if r["term"] == "obesity"]
            adjusted = list(dict.fromkeys(r["term"] for r in fit if r["term"] not in ("Intercept", "obesity")))
            data.append(dict(exposure, sample=sample, exposure="obesity", outcome="diagnosed_diabetes",
                             adjusted_variables=adjusted))
    meta.update(population="Adults 20+, positive MEC weight, valid BMI and binary self-report, known pregnancy excluded",
                method="Survey quasibinomial logit, residual-df t intervals", units="odds ratio",
                weight_variable="exam_weight", sample_size=[r["n"] for r in data],
                missing_observations=[r["excluded_from_base"] for r in data],
                missing_scope="Additional incomplete covariates after study eligibility")
    return data, meta, [r["model"] + ": " + r["warnings"] for r in data if r["warnings"] != "None"]


@register("Obesity contrast, adjustment and inference", model=MODELS, fresh=FRESH)
def get_regression_results(model, fresh=False):
    """Return the obesity odds ratio for self-reported diabetes in one model."""
    return contrasts([model], fresh)


@register("Three model-specific obesity contrasts", fresh=FRESH)
def compare_regression_models(fresh=False):
    """Compare the three original survey logistic models."""
    return contrasts(MODELS, fresh)


@register("Original and common sample estimates by model", fresh=FRESH)
def get_sensitivity_analysis(fresh=False):
    """Compare each original fit with the Model 3 complete-case sample."""
    return contrasts(MODELS, fresh, True)

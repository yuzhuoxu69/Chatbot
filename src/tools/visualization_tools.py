"""Return chart data via the registry. Render locally outside the JSON boundary."""
import plotly.graph_objects as go

from .core import register, FRESH
from .statistical_tools import select, GROUPED
from .regression_tools import contrasts, MODELS
from ..r_bridge import ROOT

TITLES = {"diabetes_by_age": "Self-reported diabetes by age",
          "obesity_by_age": "Obesity by age",
          "diabetes_by_bmi": "Self-reported diabetes by BMI category",
          "weighted_comparison": "Survey-weighted and raw adult prevalence",
          "regression_forest": "Obesity and self-reported diabetes"}


def chart_data(chart, fresh):
    if chart == "regression_forest":
        data, meta, warnings = contrasts(MODELS, fresh)
    elif chart == "weighted_comparison":
        data, meta, warnings = select(["Self-reported diabetes", "Obesity"], fresh)
    else:
        data, meta, warnings = select([GROUPED[chart]], fresh)
    meta.update(chart=chart, title=TITLES[chart])
    return data, meta, warnings


def chart_tool(key):
    def chart(fresh=False):
        return chart_data(key, fresh)
    chart.__name__ = "plot_" + key
    chart.__doc__ = TITLES[key] + ". Return the numeric input for a local Plotly figure."
    return register("Chart identifier and numeric rows without Plotly objects", fresh=FRESH)(chart)


CHARTS = {key: chart_tool(key) for key in TITLES}
globals().update({tool.__name__: tool for tool in CHARTS.values()})


def render(result):
    """Build an interactive figure from a successful chart response."""
    if not result["success"]:
        raise ValueError(result["error"])
    key = result["metadata"]["chart"]
    forest = key == "regression_forest"
    comparison = key == "weighted_comparison"
    rows = result["data"]
    label = "model" if forest else "analysis" if comparison else "group"
    labels = [r[label] + (" *" if r["warnings"] != "None" else "") for r in rows]
    points = [r["OR" if forest else "weighted"] for r in rows]
    colors = ["#A85512" if r["warnings"] != "None" else "#007976" for r in rows]
    fmt = ".2f" if forest else ".2%"
    fig = go.Figure()
    for i, r in enumerate(rows):
        x = points[i]
        n = r["n" if forest else "valid_n"]
        fig.add_trace(go.Scatter(
            x=[x], y=[labels[i]], mode="markers", name="Adjusted / crude OR" if forest else "Weighted",
            legendgroup="est", showlegend=i == 0, marker=dict(size=13, color=colors[i], symbol="diamond" if forest else "circle"),
            error_x=dict(type="data", symmetric=False, array=[r["upper"]-x], arrayminus=[x-r["lower"]],
                         color=colors[i], thickness=2, width=5),
            hovertemplate=f"{labels[i]}<br>N = {n:,}<br>Estimate {x:{fmt}}<br>95% CI {r['lower']:{fmt}} – {r['upper']:{fmt}}<extra></extra>"))
        fig.add_annotation(x=1.02, xref="paper", y=labels[i], text=f"<b>{x:{fmt}}</b>   ({r['lower']:{fmt}}–{r['upper']:{fmt}})",
                           showarrow=False, xanchor="left", font=dict(color=colors[i], size=13))
    if comparison:
        fig.add_scatter(x=[r["unweighted"] for r in rows], y=labels, name="Unweighted",
                        mode="markers", marker=dict(symbol="diamond-open",size=12,color="#4966A4"),
                        hovertemplate="%{y} · Raw %{x:.2%}<extra></extra>")
    if forest:
        fig.add_vline(x=1, line_dash="dash", line_color="#718096")
    note = ("* Model 3 has only 2 residual df. Interpret cautiously." if forest else
            "* Unstable estimate: one event and two single-PSU domain strata." if result["warnings"] else
            "95% intervals apply to weighted estimates. BMI analyses exclude known pregnancies.")
    fig.update_layout(template="plotly_white", height=470, font=dict(family="Arial",color="#16324B",size=14),
                      title=dict(text=f"<b>{TITLES[key]}</b><br><sup>NHANES 2017–2018   /   Adults aged 20+   /   95% confidence intervals</sup>",x=.035,y=.96),
                      margin=dict(l=190,r=238,t=110,b=120), legend=dict(orientation="h",y=1.16),
                      yaxis=dict(autorange="reversed",showgrid=False,automargin=True),
                      xaxis=dict(type="log" if forest else "linear", tickformat=".2g" if forest else ".0%",
                                 title="Odds ratio · BMI ≥30 vs <30 (log scale)" if forest else "Prevalence",
                                 rangemode="normal" if forest else "tozero",gridcolor="#DCE7EB"))
    fig.add_annotation(x=0,y=-.36,xref="paper",yref="paper",xanchor="left",text=note,
                       font=dict(size=12,color="#914909" if result["warnings"] else "#465E72"), showarrow=False)
    return fig


def publish():
    for key, tool in CHARTS.items():
        render(tool()).write_html(ROOT / "docs/figures" / f"{key}.html", include_plotlyjs=True,
                                  config={"displaylogo": False}, div_id=key)

"""Publish the local interactive figures and contract examples from verified snapshots."""
import json
from .tool_registry import REGISTRY, call_tool
from .tools.visualization_tools import publish
from .r_bridge import ROOT


def document():
    sections = ["""# Local NHANES analytics tools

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

Examples below use real local outputs. Expand a response to inspect its complete JSON."""]

    for name, spec in REGISTRY.items():
        args = spec["example"]
        output = call_tool(name, args)
        if not output["success"]:
            raise RuntimeError(output["error"])
        props = spec["parameters"]["properties"]
        inputs = []
        for k, value in props.items():
            status = "required" if k in spec["parameters"]["required"] else f"default {value['default']}"
            inputs.append(f"- `{k}` ({status}) — " + ", ".join(f"`{x}`" for x in value["enum"]))
        sections.extend([f"### {name}", spec["description"], spec["output"],
                         "\n".join(inputs) or "No parameters.",
                         f'```python\ncall_tool("{name}", {args!r})\n```',
                         "<details><summary>Example JSON response</summary>\n\n```json\n" +
                         json.dumps(output, indent=2, allow_nan=False, ensure_ascii=False) +
                         "\n```\n\n</details>"])
    (ROOT / "docs/analytics_tools.md").write_text("\n\n".join(sections) + "\n")


if __name__ == "__main__":
    publish()
    document()

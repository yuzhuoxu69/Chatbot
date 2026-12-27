"""Minimize tool payloads and append verified evidence locally."""
import json
import re

FIELDS = set("""relation rows columns n missing mean sd minimum maximum missing_fraction category
is_missing analysis group target_population design weight type group_n weight_excluded
pregnancy_excluded excluded_codes excluded valid_n events unweighted weighted se lower upper
df method model sample excluded_from_base design_df residual_df reference OR p exposure outcome
adjusted_variables""".split())
META = set("survey_cycle population method units weight_variable chart".split())
PRIVATE = re.compile(r"sk-[\w-]{8,}|(?:^|[\s\"'=:(])(?:/[^\s]+|[A-Za-z]:[\\/]|~/|\.\./)|"
                     r"\b(?:seqn|participant[_ ]ids?)\b|\b\d{5,6}(?:[,;\s]+\d{5,6}){2,}\b|OPENAI_API_KEY|"
                     r"[\w.+-]+@[\w.-]+\.\w+", re.I)


def aggregate(result):
    rows = [{k: v for k, v in row.items() if k in FIELDS} for row in result["data"]]
    payload = dict(data=rows, metadata={k: v for k, v in result["metadata"].items() if k in META},
                   warnings=result["warnings"])
    encoded = json.dumps(payload, allow_nan=False, ensure_ascii=False)
    if PRIVATE.search(encoded):
        raise ValueError("Blocked sensitive output")
    return payload


def evidence(name, args, payload):
    units = payload["metadata"].get("units", "")
    lines = []
    for r in payload["data"]:
        if "OR" in r:
            line = (f"{r['model']} ({r['sample']}) · weighted obesity OR {r['OR']:.3f} "
                    f"(95% CI {r['lower']:.3f}–{r['upper']:.3f}), p={r['p']:.4g}, "
                    f"n={r['n']:,}, events={r['events']}, residual df={r['residual_df']}. "
                    "Odds, not risk. Cross-sectional association only.")
        elif "weighted" in r:
            fmt = ".2%" if r["type"] == "proportion" else ".3f"
            unit = "" if fmt == ".2%" else " " + units
            line = (f"{r['analysis']} · {r['group']} · weighted {r['weighted']:{fmt}}{unit} "
                    f"(95% CI {r['lower']:{fmt}}–{r['upper']:{fmt}}), "
                    f"unweighted {r['unweighted']:{fmt}}{unit}, n={r['valid_n']:,}.")
        else:
            line = f"Unweighted {args.get('view', '')} {args.get('variable', '')} · " + ", ".join(
                f"{k}={v:,}" if type(v) is int else f"{k}={v}" for k, v in r.items())
        lines.append(line)
    return lines


def format_answer(text, results, warnings):
    parts = ["NHANES 2017–2018"]
    if text and not re.search(r"\d", text) and not PRIVATE.search(text):
        parts.append(text.strip())
    for name, args, payload in results:
        parts.extend(evidence(name, args, payload))
    if len(parts) == 1:
        parts.append("No verified estimate is available. Please clarify the population and measure.")
    parts.extend("Caution: " + w for w in warnings)
    return "\n".join(parts)

"""Bounded, stateless Responses loop with injected clients and local audit records."""
import json
import re
from time import perf_counter

from ..tool_registry import REGISTRY, call_tool
from ..tools import database_tools
from .config import Settings
from .prompts import SYSTEM_PROMPT
from .response_formatter import PRIVATE, aggregate, format_answer
from .tool_schemas import function_tools, validate

MAX_ROUNDS = 6
RAW = {name for name in REGISTRY if hasattr(database_tools, name)}
POPULATION = re.compile(r"\bweighted\b|\b(?:US|United States|national) population\b|"
                        r"\b(?:US|American) adults\b|美国总体|美国成年|(?<!未)加权", re.I)
COUNTS = re.compile(r"how many (?:participants|adults)|raw sample (?:size|count)|原始样本数量", re.I)


def route_allowed(question, name):
    if POPULATION.search(question) and name in RAW:
        return False
    if COUNTS.search(question) and not POPULATION.search(question) and name not in RAW:
        return False
    return True


def ask(question, client, settings=None, *, audit_sink=None):
    cfg = settings or Settings.from_env()
    started = perf_counter()
    records, results, warnings = [], [], []
    usage = {"input_tokens": None, "output_tokens": None, "cost": None}
    rounds = 0

    def finish(text="", error=None):
        audit = dict(calls=records, tool_calls=len(records), rounds=rounds, usage=usage,
                     latency_ms=round((perf_counter()-started)*1000, 3), error_category=error,
                     warnings=list(dict.fromkeys(warnings)))
        if audit_sink is not None:
            audit_sink(audit)
        return dict(answer=format_answer(text, results, audit["warnings"]), evaluation=audit,
                    results=[dict(tool=name, parameters=args, **payload) for name, args, payload in results])

    if not isinstance(question, str) or not question.strip() or len(question) > 4000:
        return finish("Please provide a short question.", "invalid_question")
    if PRIVATE.search(question) or (cfg.api_key and cfg.api_key.get_secret_value() in question):
        return finish("Remove identifiers, credentials and private details before asking.", "privacy")
    history = [{"role": "user", "content": question}]
    seen = set()
    while rounds < MAX_ROUNDS:
        rounds += 1
        try:
            reply = client.responses.create(
                model=cfg.model, instructions=SYSTEM_PROMPT, input=list(history),
                tools=function_tools(), store=False, max_output_tokens=cfg.max_output_tokens,
                tool_choice="none" if len(records) >= cfg.max_tool_calls else "auto")
        except Exception:
            return finish("The model request failed.", "client_failure")
        if getattr(reply, "status", "completed") != "completed":
            return finish("The response was incomplete.", "incomplete_response")
        for key in ("input_tokens", "output_tokens"):
            value = getattr(getattr(reply, "usage", None), key, None)
            if type(value) is int:
                usage[key] = (usage[key] or 0) + value
        calls = [item for item in reply.output if item.type == "function_call"]
        if not calls:
            if records and not results:
                return finish("No verified result was returned.", records[-1]["error_category"])
            return finish(reply.output_text)
        if len(calls) + len(records) > cfg.max_tool_calls:
            return finish("Tool call limit reached.", "tool_limit")
        for item in calls:
            t0 = perf_counter()
            name, cid = item.name, item.call_id
            if not isinstance(cid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,160}", cid) or cid in seen:
                return finish("Invalid tool call identifier.", "invalid_call_id")
            seen.add(cid)
            valid_name = type(name) is str and name in REGISTRY
            args, err, alerts = {}, None, []
            try:
                if not valid_name:
                    raise ValueError()
                args = validate(name, item.arguments)
            except (ValueError, TypeError, RecursionError):
                err = "invalid_arguments" if valid_name else "unknown_tool"
            if not err and not route_allowed(question, name):
                err = "population_mismatch"
            if not err:
                try:
                    local = call_tool(name, args)
                    if not local["success"]:
                        err = "tool_failure"
                    else:
                        payload = aggregate(local)
                        alerts = payload["warnings"]
                        warnings.extend(alerts)
                        results.append((name, args, payload))
                except Exception:
                    err = "tool_failure"
            records.append(dict(tool_name=name if valid_name else None, parameters=args,
                                success=err is None, error_category=err, warnings=alerts,
                                latency_ms=round((perf_counter()-t0)*1000, 3)))
            if err == "population_mismatch":
                return finish("Please clarify whether you want raw counts or survey-weighted estimates.", err)
            if err in ("invalid_arguments", "unknown_tool"):
                return finish("Unsupported tool or parameters. Please clarify your request.", err)
            history.append(dict(type="function_call", call_id=cid, name=name,
                                arguments=json.dumps(args, allow_nan=False)))
            history.append(dict(type="function_call_output", call_id=cid,
                                output=json.dumps({"error": err} if err else payload, allow_nan=False)))
    return finish("Request round limit reached.", "round_limit")

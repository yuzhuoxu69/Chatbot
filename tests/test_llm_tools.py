"""Offline registry and privacy tests. No live SDK client is constructed."""
import json
import pytest
from pydantic import ValidationError
from openai.types.responses import FunctionTool

from src.llm.client import create_client
from src.llm.config import Settings
from src.llm.tool_schemas import function_tools, validate
from src.llm.response_formatter import aggregate
from src.tool_registry import REGISTRY, call_tool


@pytest.mark.parametrize("tool", function_tools(), ids=lambda s: s["name"])
def test_sdk_contract(tool):
    FunctionTool.model_validate(tool)
    name = tool["name"]
    params = tool["parameters"]
    assert tool["strict"] and not params["additionalProperties"]
    assert set(params["required"]) == set(params["properties"])
    source = REGISTRY[name]["parameters"]["properties"]
    args = {k: spec.get("default", spec["enum"][0]) for k, spec in source.items()}
    result = call_tool(name, validate(name, json.dumps(args)))
    assert result["success"]
    payload = json.dumps(aggregate(result), allow_nan=False)
    for forbidden in ("result_source", "participant_id", "SEQN", "batch_warnings", ".csv", "/Users/"):
        assert forbidden not in payload


@pytest.mark.parametrize("raw", ['{}','{"fresh":1}', '{"fresh":true,"fresh":false}',
                                 '{"fresh":false,"sql":"SELECT 1"}','null','bad json'])
def test_reject(raw):
    with pytest.raises(ValueError):
        validate("get_diabetes_by_age", raw)


def test_config(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("LLM_MAX_TOOL_CALLS", "3")
    cfg = Settings.from_env()
    assert cfg.api_key is None and cfg.max_tool_calls == 3
    with pytest.raises(RuntimeError):
        create_client(cfg)
    with pytest.raises(RuntimeError):
        create_client(cfg, enable_live=True)
    with pytest.raises(ValidationError):
        Settings(max_tool_calls=6)
    assert len(function_tools()) == len(REGISTRY) == 18
    assert "api_key" not in cfg.model_dump()

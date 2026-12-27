"""Derive strict Responses function tools from the Phase 4C registry."""
import json
from copy import deepcopy
from ..tool_registry import REGISTRY


def function_tools():
    tools = []
    for name, spec in REGISTRY.items():
        schema = deepcopy(spec["parameters"])
        schema["required"] = list(schema["properties"])
        for field in schema["properties"].values():
            if "default" in field:
                default = json.dumps(field.pop("default"))
                field["description"] = f"Use {default} unless the user specifies otherwise."
        tools.append(dict(type="function", name=name, description=spec["description"] + " " + spec["output"],
                          parameters=schema, strict=True))
    return tools


def unique_object(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate argument")
    return result


def validate(name, raw):
    if name not in REGISTRY or not isinstance(raw, str) or len(raw) > 2048:
        raise ValueError("Invalid call")
    args = json.loads(raw, object_pairs_hook=unique_object)
    props = REGISTRY[name]["parameters"]["properties"]
    if type(args) is not dict or args.keys() != props.keys():
        raise ValueError("Incorrect fields")
    for key, value in args.items():
        expected = {"boolean": bool, "string": str}[props[key]["type"]]
        if type(value) is not expected or value not in props[key]["enum"]:
            raise ValueError("Unsupported value")
    return args

"""Closed registry and JSON response contract."""
from functools import wraps
import inspect
import json
import math

REGISTRY = {}
HANDLERS = {}
FRESH = (False, True)


def clean(value):
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(x) for x in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if type(value) in (str, bool, float, int, type(None)):
        return value
    return None


def response(name, params, data=None, metadata=None, warnings=(), error=None):
    result = clean(dict(success=error is None, tool_name=name, parameters=params, data=data,
                        metadata={"data_source": "NHANES", "survey_cycle": "2017-2018",
                                  **(metadata or {})}, warnings=list(dict.fromkeys(warnings)), error=error))
    json.dumps(result, allow_nan=False)
    return result


def register(output, **options):
    options = {key: tuple(values) for key, values in options.items()}
    def decorate(func):
        name = func.__name__
        sig = inspect.signature(func)
        required = [k for k, p in sig.parameters.items() if p.default is inspect.Parameter.empty]
        props = {}
        for key, choices in options.items():
            props[key] = {"type": "boolean" if key == "fresh" else "string", "enum": list(choices)}
            if key not in required:
                props[key]["default"] = sig.parameters[key].default
        REGISTRY[name] = dict(name=name, description=func.__doc__, output=output,
                              parameters=dict(type="object", properties=props, required=required,
                                              additionalProperties=False),
                              example={k: options[k][0] for k in required})

        @wraps(func)
        def wrapped(*args, **kwargs):
            params = kwargs
            try:
                bound = sig.bind(*args, **kwargs)
                bound.apply_defaults()
                params = dict(bound.arguments)
                for k, v in params.items():
                    if type(v) is not type(options[k][0]) or v not in options[k]:
                        raise ValueError(f"Unsupported {k}. Allowed values: {list(options[k])}")
                return response(name, params, *func(**params))
            except Exception as exc:
                return response(name, params, error=str(exc) or type(exc).__name__)
        HANDLERS[name] = wrapped
        return wrapped
    return decorate

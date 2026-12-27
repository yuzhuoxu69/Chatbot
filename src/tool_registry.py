"""Public JSON-schema registry. Only registered handlers can run."""
from .tools import database_tools, statistical_tools, regression_tools, visualization_tools
from .tools.core import REGISTRY, HANDLERS, response


def call_tool(name, parameters=None):
    if not isinstance(name, str) or name not in HANDLERS:
        return response(name, {}, error="Unknown tool")
    if parameters is None:
        parameters = {}
    if not isinstance(parameters, dict) or not all(isinstance(k, str) for k in parameters):
        return response(name, {}, error="Expected a JSON object")
    return HANDLERS[name](**parameters)

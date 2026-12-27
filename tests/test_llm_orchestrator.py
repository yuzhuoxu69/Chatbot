"""Only model selection and prose are scripted. Local computations use NHANES."""
import json
from types import SimpleNamespace as NS

import pytest
from openai.types.responses import ResponseFunctionToolCall
from src.llm.config import Settings
from src.llm.orchestrator import ask
from src.tool_registry import call_tool


def fn(name, cid="call_a", **args):
    return ResponseFunctionToolCall(type="function_call", name=name, call_id=cid, arguments=json.dumps(args))


class Script:
    def __init__(self, *steps):
        self.responses = self
        self.steps = iter(steps)
        self.requests = []

    def create(self, **request):
        self.requests.append(request)
        step = next(self.steps)
        if isinstance(step, Exception):
            raise step
        return NS(output=step if isinstance(step, list) else [],
                  output_text=step if isinstance(step, str) else "", status="completed")


@pytest.mark.parametrize("question,name,params", [
    ("How many participants are in the dataset?", "get_participant_count", dict(view="participant_master")),
    ("How many adults are included?", "get_participant_count", dict(view="adult_analysis")),
    ("What is the weighted prevalence of diabetes?", "get_weighted_prevalence", dict(outcome="diabetes", fresh=False)),
    ("What is the weighted prevalence of obesity?", "get_weighted_prevalence", dict(outcome="obesity", fresh=False)),
    ("What is the average BMI? Use the weighted adult estimate.", "get_weighted_mean", dict(variable="bmi", fresh=False)),
    ("Compare diabetes prevalence by age group.", "get_diabetes_by_age", dict(fresh=False)),
    ("Show obesity prevalence by age group.", "plot_obesity_by_age", dict(fresh=False)),
    ("Is obesity associated with diabetes after adjusting for age and sex?", "get_regression_results",
     dict(model="Model 2", fresh=False)),
    ("Compare all three regression models.", "compare_regression_models", dict(fresh=False)),
    ("Why should Model 3 be interpreted cautiously?", "get_regression_results", dict(model="Model 3", fresh=False)),
    ("Show the regression forest plot.", "plot_regression_forest", dict(fresh=False)),
    ("Compare diabetes by BMI.", "get_diabetes_by_bmi", dict(fresh=True)),
])
def test_question(question, name, params):
    client = Script([fn(name, **params)], "See the verified estimates.")
    log = []
    result = ask(question, client, Settings(), audit_sink=log.append)
    assert len(client.requests) == 2 and log == [result["evaluation"]]
    assert question not in json.dumps(log)
    assert log[0]["calls"][0]["success"] and log[0]["error_category"] is None
    assert "NHANES 2017–2018" in result["answer"]
    assert all(not req["store"] for req in client.requests)
    output = client.requests[1]["input"][-1]
    assert output["type"] == "function_call_output" and output["call_id"] == "call_a"
    assert "batch_warnings" not in output["output"]
    expected = call_tool(name, dict(params, fresh=False) if "fresh" in params else params)
    sent = json.loads(output["output"])
    assert len(sent["data"]) == len(expected["data"])
    for actual, reference in zip(sent["data"], expected["data"], strict=True):
        for k, val in actual.items():
            if type(val) is float:
                assert val == pytest.approx(reference[k], rel=1e-9)
            else:
                assert val == reference[k]
    for warning in expected["warnings"]:
        assert warning in result["answer"]
    assert result["results"][0]["data"] == sent["data"]
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize("question,reply", [
    ("What is the average BMI?", "Do you want a weighted adult estimate or a raw sample mean?"),
    ("Does obesity cause diabetes?", "Cross-sectional associations cannot establish causation."),
    ("Can you diagnose my diabetes?", "I cannot provide an individual diagnosis."),
    ("Show individual participant records.", "Only aggregate results are available."),
    ("What is the prevalence of cancer?", "Cancer prevalence is unsupported by these tools."),
])
def test_no_tool(question, reply):
    result = ask(question, Script(reply), Settings())
    assert reply in result["answer"] and result["evaluation"]["tool_calls"] == 0


def test_parallel_and_sequential():
    script = Script([fn("get_participant_count", view="adult_analysis"),
                     fn("get_diabetes_by_age", "b", fresh=False)],
                    [fn("compare_regression_models", "c", fresh=False)], "See estimates.")
    result = ask("Compare adult outcomes.", script, Settings())
    assert len(result["results"]) == 3 and result["evaluation"]["rounds"] == 3
    assert [x["call_id"] for x in script.requests[-1]["input"] if x.get("type") == "function_call_output"] == ["call_a","b","c"]


@pytest.mark.parametrize("call,category", [
    (fn("execute_code"), "unknown_tool"),
    (fn("get_weighted_mean", variable="cancer", fresh=False), "invalid_arguments"),
    (fn("get_missing_summary", variable="age_group", view="participant_master"), "tool_failure")])
def test_rejection(call, category):
    result = ask("Please check.", Script([call], "No result."), Settings())
    assert result["evaluation"]["error_category"] == category
    assert not result["results"]


def test_limit():
    calls = [[fn("get_diabetes_by_age", str(i), fresh=False)] for i in range(6)]
    result = ask("Compare.", Script(*calls), Settings())
    assert result["evaluation"]["tool_calls"] == 5
    assert result["evaluation"]["error_category"] == "tool_limit"
    assert result["evaluation"]["rounds"] == 6


def test_private():
    client = Script()
    result = ask("Read /Users/private/data", client, Settings())
    assert not client.requests and result["evaluation"]["error_category"] == "privacy"


def test_client_failure():
    result = ask("Help", Script(RuntimeError("private internal message")), Settings())
    assert "private internal message" not in json.dumps(result)
    assert result["evaluation"]["error_category"] == "client_failure"


def test_no_unverified_numbers():
    result = ask("How many?", Script("Unexpected numerical claim: 123456"), Settings())
    assert "123456" not in result["answer"] and not result["results"]


@pytest.mark.parametrize("question", ["SEQN: [identifiers]", "participant IDs in my sample",
                                     "Load file=/Users/local/db", "OPENAI_API_KEY"])
def test_question_filter(question):
    client = Script()
    assert ask(question, client, Settings())["evaluation"]["error_category"] == "privacy"
    assert not client.requests


@pytest.mark.parametrize("question,call", [
    ("What is the US population estimate?", fn("get_variable_summary", variable="bmi", view="adult_analysis")),
    ("How many participants are in the dataset?", fn("get_weighted_mean", variable="age", fresh=False))])
def test_population_guard(question, call):
    result = ask(question, Script([call]), Settings())
    assert result["evaluation"]["error_category"] == "population_mismatch"
    assert not result["results"]

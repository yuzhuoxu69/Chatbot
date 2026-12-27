# Phase 5A | Offline validation

Run `.venv/bin/python -m pytest -q` from the project root. The full suite passed **129 tests with zero failures**, including 73 prior cases and 56 new cases. The environment passed pip check. Installed versions were openai 3.76.1, python-dotenv 1.2.5 and pydantic 2.14.4.

## Mock LLM testing

A scripted Responses interface supplied tool selections and qualitative prose. SDK FunctionTool and ResponseFunctionToolCall types checked local compatibility. The suite exercises all 18 schemas, argument validation, multiple calls in one or more rounds, the five-call ceiling, privacy screening, routing mismatches, unsupported tools, failed local operations, model request errors and a no-tool branch.

| Question or intent | Scripted expectation |
| --- | --- |
| Total participants | participant_master count |
| Adult participants | adult_analysis count |
| Weighted diabetes prevalence | Diabetes prevalence tool |
| Weighted obesity prevalence | Obesity prevalence tool |
| Average BMI | Clarify weighting, then separately exercise weighted adult BMI |
| Diabetes by age | Age-group domain estimates |
| Obesity by age | Chart data |
| Age and sex adjustment | Model 2 |
| All models | Three obesity contrasts |
| Model 3 caution | Residual df warning |
| Forest plot | Interactive chart data and warning |
| Causality | Explain cross-sectional limits |
| Individual diagnosis | Decline diagnosis |
| Participant records | Aggregate-only scope |
| Cancer prevalence | Unsupported analysis |

The scripted replies for clarification and limitations test orchestration only. They cannot measure independent model judgment or routing accuracy.

## Real local analytics execution

Requests ran through the existing call_tool interface with real NHANES 2017–2018 data. The tests compare numeric payloads to Phase 4C outputs. Local fresh R execution covers diabetes by BMI and the existing regression tests. Prior CSV precision comparisons and database validations also passed. A legitimate incompatible field/view combination triggered the local failure path. No fabricated statistics were used.

The underweight diabetes warning and Model 3 low residual df warning were preserved. Structured outputs omit batch logs and participant IDs. The evaluation sink records operational summaries only.

## Live API testing not performed

No live model requests, API keys, token charges, external data uploads, RAG or chat UI.
Before live integration, verify chosen-model compatibility, routing accuracy, warning interpretation, privacy controls and usage accounting in a separately authorized evaluation.

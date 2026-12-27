# Phase 5A | Offline Responses architecture

The local boundary is `src.llm.orchestrator.ask(question, client, settings)`. Inject a client with a Responses-compatible `responses.create` method. No client is created at import. The test suite supplies a scripted client only.

## Modules

| Module | Responsibility |
| --- | --- |
| config.py | Pydantic settings with optional dotenv and process environment overrides |
| client.py | Explicit opt-in SDK factory, fixed endpoint, zero retries and 30-second client timeout |
| prompts.py | English instructions for survey interpretation, scope, clarification and privacy |
| tool_schemas.py | Strict Responses function declarations and independent argument validation |
| orchestrator.py | Bounded call loop, routing checks, local audit and usage hooks |
| response_formatter.py | Aggregate field allowlist, sensitive input screen and local evidence rendering |

## Configuration

The empty keys in `.env.example` are placeholders. Leave them empty for offline tests.
OPENAI_API_KEY is excluded from settings serialization and representation. OPENAI_MODEL
defaults to an offline sentinel. LLM_MAX_TOOL_CALLS accepts 1–5 and defaults to 5.
LLM_MAX_OUTPUT_TOKENS defaults to 1200 per request and accepts 1–16384.
The factory requires explicit enable_live=True, a configured model and credentials.
Do not commit credentials. This phase does not invoke the live factory.

## Request flow

1. Screen the question for obvious identifiers, credentials and file paths. Reject unsafe questions locally.
2. Generate 18 flat function tools from REGISTRY. Strict schemas require every property. The former defaults appear in descriptions. For example, a cached prevalence call uses {"outcome":"diabetes","fresh":false}.
3. Send instructions, tool definitions and the question through the injected interface with store=false. Accept multiple calls in a response. Reject unknown names, duplicate keys, wrong types, out-of-range enums, invalid IDs and excessive batches. Explicit population/count cues trigger conservative routing checks.
4. Dispatch only via call_tool. Phase 4C handles DuckDB, R, caching and chart data. The bridge never receives model-generated code. Only validated call identifiers, names, arguments and aggregate function_call_output items are replayed. Internal logs, local paths, raw errors, chart HTML and participant rows are excluded.
5. Return tool outputs to the model for qualitative interpretation. The formatter appends verified numbers and warnings locally. Model prose with digits is discarded. The original local chart renderer can use the returned chart metadata and rows in the Phase 4C success envelope.
6. Stop after at most six model requests and five tool calls per question. Disable tool selection when the budget is spent. A failed tool contributes a generic error. Unknown or invalid calls stop locally.

## Evaluation and limitations

The result contains answer, results and evaluation. Pass audit_sink=records.append to retain
a local event per question. It contains validated parameters, tool names, error categories,
latency in milliseconds, warnings, call counts and rounds. No question or transcript is
stored by this hook. Input/output token counters are populated only when supplied.
Cost stays null pending an approved pricing policy.

Input screening is heuristic. It cannot guarantee de-identification of unrestricted text.
Never submit patient records. Review small-cell disclosure and access controls before
external use. Prompt rules and keyword checks cannot guarantee correct natural-language
routing or interpretation. The current stateless replay is for plain function calls.
Models requiring reasoning-item replay need separate compatibility and privacy review
before enabling them. No live API behavior, billing or retention was evaluated.

References used for the interface design include the [developer quickstart](https://developers.openai.com/api/docs/quickstart)
and [Responses function calling guide](https://developers.openai.com/api/docs/guides/function-calling/).

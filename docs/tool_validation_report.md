# Phase 4C | Analytics tool validation

Run from the project root with `.venv/bin/python -m pytest -q`. The full suite passed 73 tests with zero failures (56 analytics cases and 17 existing database cases). R computation warnings are retained in tool results. No pytest warnings remained.

## Benchmarks

| Quantity | Observed, rounded for display | Reference |
| --- | ---: | --- |
| All participants | 9,254 | participant_master |
| Adults | 5,569 | adult_analysis |
| Weighted self-reported diabetes | 11.7647% | Phase 4A |
| Weighted obesity | 42.5088% | Phase 4A |
| Weighted mean BMI | 29.8052 kg/m² | Phase 4A |
| Model 1 obesity OR | 2.56691 | Phase 4B |
| Model 2 obesity OR | 2.85665 | Phase 4B |
| Model 3 obesity OR | 3.20556 | Phase 4B |

The fresh path ran the actual R routines. Comparisons covered all 18 descriptive rows and 26 coefficient rows from five fits, using the original CSV precision with relative tolerance 1e-9 and absolute tolerance 1e-13. Six sensitivity contrasts were checked against sensitivity_analysis.csv at relative tolerance 1e-10. Model 3 is shared across the two sample definitions. The comparison checks integration with validated statistical routines, not an independent re-estimation of their methodology.

## Contract and safeguards

- All 18 registry examples and supported non-refresh parameter combinations were exercised. Strict JSON serialization succeeded. Missing events for means and missing categories remain JSON null. A blank coefficient reference stays an empty string.
- Unknown tools, SQL-like identifiers, unlisted fields, incompatible views, extra parameters and incorrect types were rejected. A write probe on the read-only connection failed as intended.
- Subprocess timeout, nonzero exit, missing Rscript and malformed stdout were tested with controlled process failures. Actual statistical estimates came from the real data. Additional tests reject missing or duplicate domains, nonfinite estimates and inconsistent denominators, and confirm that raw R stderr remains local.
- Plotly figure creation, confidence bars, logarithmic forest axis and offline HTML bundles were verified programmatically. Visual rendering across browsers was not tested.
- SHA-256 checks confirmed the original database, previous documentation and CSV snapshots, Phase 4A/4B R scripts and original PNG remained unchanged.

## Alerts for downstream consumers

The underweight diabetes estimate has one event among 81 eligible adults, sparse cells, single-PSU domain contributions and relative SE above 30%. Model 3 has only two residual degrees of freedom. Preserve these warnings in any user-facing answer. Batch logs may include unrelated alerts. Use the top-level warnings for the selected analysis.

The interface is ready for local function-calling integration tests. No live model, credential, external upload, RAG pipeline or chat UI was used. Before external deployment, review aggregate disclosure rules and exclude internal logs from model messages.

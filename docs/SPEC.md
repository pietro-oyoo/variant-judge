# Variant Judge v0.1 (0.1.1) - Specification

## Problem
A/B comparisons of prompts, procedures or tools are often decided on a handful of runs, with different criteria between variants, help given and not recorded, and time, errors and success merged into one impression. The result is a "winner" the data do not support.

## Goals
- Compare two variants only on scenarios with identical task and criteria (fingerprint).
- Keep outcomes apart: completion without help, with help, not completed, missing, non-equivalent criteria; time, errors and help as separate measures.
- Give at most one verdict, on completion without help, only when explicit rules are met; otherwise "No verdict: insufficient data" with reasons.
- Deterministic, offline, no dependencies; a skill usable with or without the CLI.

## Non-goals (v0.1)
- Repeated trials, effect sizes, confidence intervals, Bayesian analysis, more than two variants, multiple-comparison correction.

## Requirements and acceptance
| Requirement | Acceptance (tested) |
|---|---|
| Fingerprint changes with task text or criteria (order included), not with the id | `test_fingerprint_covers_task_and_criteria_in_order` |
| Outcome classification incl. "not recorded" | `ClassifyTest` |
| Exact sign test | known values (n = 5, 6, 9) |
| Verdict only with enough pairs, limited exclusions and p ≤ alpha | `VerdictTest` (each reason) |
| Non-equivalent runs excluded, never compared | `test_non_equivalent_criteria_are_excluded_not_compared` |
| Help counts against completion without help | `test_help_counts_against_unaided_completion` |
| Time compared only where both completed without help | `test_time_is_compared_only_where_both_completed_unaided` |
| No overall winner, ever | JSON `overall_winner` is null (CLI and demo tests) |
| Strict inputs (unknown keys/columns, duplicates, bad values) | `InputTest` |
| Outputs never overwrite inputs; deterministic bytes | CLI tests |
| Artificial demo, byte-identical to `samples/` | demo tests |
| Duplicate CSV column names refused with a clear message (0.1.1) | `test_duplicate_csv_header_is_refused`, `test_duplicate_header_is_refused_even_when_values_agree` |
| Time ties never share a counter with a variant, whatever its label (0.1.1) | `test_variant_called_tie_does_not_share_the_tie_counter`, `test_tie_variant_json_and_report_keep_fields_apart` |

## Test strategy
Unit tests for the model, classification, sign test and each verdict rule; CLI tests for exit codes, determinism, injection and output safety; demo end to end; manifest check. Python 3.11 and 3.13, offline.

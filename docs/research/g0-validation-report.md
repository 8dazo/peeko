# Plaintext validation report

11 December 2026 · G0-08 revision 2 and [G0-09](g0-09-decision.md) · base 608d2bd. Only local synthetic plaintext work is authorized. G0-07 remains paused.

## Run locally

Use an existing [verified v1 export](g0-plaintext-fixtures.md#verify-a-saved-export). On a new checkout, generate it once with `python3 -m tools.fixtures build/g0-plaintext-v1 --all` after checking readiness. Keep report output outside the export directory because the verifier rejects extra files.

```sh
python3 tools/check_gates.py --require-plaintext
python3 -m tools.validation_report build/g0-plaintext-v1
```

For a single export, append `--single-index-sha256` followed by the independently retained SHA-256 of its entire SHA256SUMS file. A single PASS covers only that fixture. The default requires the pinned full suite. Save stdout locally under the ignored build directory if needed. Check the exit code before consuming a saved report.

## Interpretation

The [reporter](../../tools/validation_report.py) consumes the [integrity verifier's](../../tools/verify_fixtures.py) checked bytes once. The verifier checks the trusted index, canonical manifests, file digests, layout, inputs and exact rational scores. The reporter separately computes each row using binary64 products, math.fsum and one bias addition. It constructs the v1 trailing zero and checks the vector against the verified references using [OutputMap](../../tools/output_map.py). The inclusive real bound is 1e-5 + 1e-5 × |reference|, with a zero reference for padding. A constructed zero tests the local layout only. No conclusions about a backend's padding follow.

The JSON contains schema version 1, scope (suite or single), source (local_fsum or supplied_plaintext), status, aggregate counts and sorted failed_fixture_ids. Each fixture counts once. The dimension, batch and case breakdowns are separate views of the same fixtures. In each group expected equals passed + failed + missing. Output counts exclude padding. A batch contributes its logical rows to in_passing_fixtures only if the entire batch and padding pass. No partial credit or inferred count of erroneous individual slots.

| Result | Meaning |
|---|---|
| PASS | Every expected fixture was observed and passed. CLI exits 0. |
| FAIL | At least one known fixture failed accuracy, ordering, shape, type, finiteness or padding. Failure takes precedence over missing coverage. CLI exits 1. |
| INCOMPLETE | At least one fixture lacks observations and no observed fixture failed. Possible with a partial in-memory input. Never count this as PASS. |
| No report | Invalid arguments, unavailable authorization, invalid bundle or unknown observation IDs. The CLI exits 2 with a generic diagnostic. No partial JSON is emitted. |

Prefer [ordered observation records and Phase A validation](g0-phase-a.md) to detect duplicate IDs before indexing. For already unique synthetic observations in local memory, call `build_report(directory, observations=by_id)` with a Path and a dictionary from verified ID to an ordered list of (integer slot, float value) tuples, including padding. Use the same single_index_sha256 argument for a single export. Omitted IDs are missing. A present malformed vector fails. The dictionary must contain unique IDs before construction. Unknown keys reject the entire report. Supplying an empty dictionary never falls back to generated scores. The CLI always uses local_fsum.

Only trusted fixture IDs for failed comparisons appear individually. No arrays, references, scores, residuals, paths, arbitrary identifiers, checksums, timings or underlying exception text are reported. IDs encode the synthetic case and shape. Keep reports local. This output policy does not erase process memory or authorize private inputs. A late integrity error discards earlier counts. Use the separate integrity checker for local diagnostics.

## Verification

Darwin arm64, Python 3.14.7. Two CLI runs on the pinned saved suite produced byte-identical JSON. The local copy is in `build/g0-validation-report.json`. The tests and code are tracked, the generated report and bundles are ignored.

| Scope | Observed |
|---|---|
| Overall | 1,012 passed, 0 failed, 0 missing, no failed IDs. All 5,736 logical outputs belonged to passing fixtures. |
| Dimensions | 253 fixtures each for 8, 32, 50 and 128. |
| Batch sizes | 1,000 single-row fixtures and four each at 32, 128 and 1,024 rows. |
| Cases | 200 each for sparse, signed, cancellation, extrema and bias, plus 12 batches. |

- `python3 -m unittest discover -s tests -p 'test_validation_report.py' -v` passed all eight [report tests](../../tests/test_validation_report.py). They cover deterministic output, counts, mixed failures, missing data, redaction, unknown IDs, denied authorization, corruption and interrupted verification.
- `python3 -m unittest discover -s tests` passed 38/38. From experiments/phase-0, `python3 -m unittest -v test_benchmark.TestBenchmark.test_invalid_input` passed. The real CKKS test remained excluded under [ADR 0006](../decisions/0006-plaintext-g0.md). No other skips.
- `python3 tools/check_gates.py` returned G0 8/9 HOLD and later gates HOLD. The scoped check returned READY and `--require G0` exited 1 as expected. No installations, timing study, encrypted operations, G1 credit or signoffs.

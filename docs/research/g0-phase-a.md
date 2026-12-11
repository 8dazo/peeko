# Phase A · Synthetic plaintext reliability

11 December 2026 · G0-08 and [G0-09](g0-09-decision.md) · base 8563233. The founder directed continued work on the remaining permitted tasks while indefinitely deferring G0-07. Leave rights research out of the active backlog unless explicitly reopened. Existing clearance requirements, [ADR 0006](../decisions/0006-plaintext-g0.md) and signoffs remain unchanged.

## Supply observations without losing duplicate IDs

After `python3 tools/check_gates.py --require-plaintext` returns READY, use the [report API](../../tools/validation_report.py) with an ordered list or tuple of (fixture ID, vector) tuples. Keep this synthetic data in local memory. Do not collapse records into a dictionary first. The existing observations dictionary API remains available for already unique data. It cannot recover overwritten IDs.

```python
from pathlib import Path
from tools.validation_report import build_report

root = Path("build/g0-plaintext-v1")
records = [("d8-b1-sparse-00", [(0, 0.0), (1, 0.0)])]
partial = build_report(root, observation_records=records)
assert partial["status"] == "INCOMPLETE"
assert partial["fixtures"]["missing"] == 1011
```

- Reject malformed record envelopes, non-string or empty IDs, duplicate IDs in either order, unknown IDs, oversized collections and ambiguous input sources. No partial report or untrusted ID is returned. Membership is checked against the verified export. Fixture order is free, slot order is strict.
- A missing record counts as missing. An empty collection has zero coverage. A known ID with a malformed, nonfinite, inaccurate or incorrectly padded vector counts as failed. Failures override INCOMPLETE. Only omitting both observation inputs selects the local calculation.
- See the [report contract](g0-validation-report.md) for the CLI, single-bundle digest and privacy rules. The CLI computes local scores. There is no raw observation file importer.

## Check and compare reports

[Report checks](../../tools/report_checks.py) operate on in-memory dictionaries. Every report is checked before return. For a full suite use `validate_report(report)`. For single scope supply `single_fixture_id` from the verified index. Aggregate fields cannot distinguish two successful single fixtures of the same shape and family, so single reports are excluded from regression comparisons.

```python
import json
from pathlib import Path
from tools.report_checks import compare_reports
from tools.validation_report import build_report

before = json.loads(Path("build/g0-validation-report.json").read_text(encoding="utf-8"))
after = build_report(Path("build/g0-plaintext-v1"))
change = compare_reports(before, after)
```

Use only trusted local reports. Aggregates cannot authenticate provenance or recover duplicate keys discarded by a JSON loader. The validator checks the exact v1 fields, source, scope, nonnegative integer counts, verdict, failed IDs, expected fixture groups and row totals. It checks that reported missing counts fit the remaining fixture capacity for every subset of dimensions, separating single-row cases from batch sizes. This rejects impossible combinations even when individual totals agree.

The comparator requires full v1 suites from the same calculation source. Deltas are current minus prior. A new failed ID or increased missing count in any dimension, case or batch group flags regression. A failure that disappears may have become missing. Always check current status separately. Two identical failing reports show no change. Missing IDs are not retained, so swaps within identical coverage groups may be invisible. No raw scores, per-slot diagnostics, timings or performance comparisons are produced.

## Layouts and numerical limits

[OutputMap.synthetic](../../tools/output_map.py) accepts 1 through 1,024 logical rows. The default trailing layout retains the v1 output order followed by one zero. Interleaved places outputs at even positions and padding at odd positions. Reversed uses leading padding then reverse row order. These extra layouts are isolated logical tests. The saved v1 format, pinned digest, reporter layout and coverage thresholds are unchanged. [Accuracy tests](../../tests/test_accuracy.py) include adjacent floats around both tolerance edges at ±129, signed subnormals and halfway rounding. [Layout tests](../../tests/test_output_map.py) check order and padding faults.

## Evidence and replay

Darwin arm64, Python 3.14.7. Existing local Python standard library only. No installation, encrypted execution, benchmark, outreach or G1 evidence.

- `python3 -m unittest discover -s tests -p test_plaintext_workflow.py -v` passed 4/4 [workflow tests](../../tests/test_plaintext_workflow.py). A new full export passed independent verification. A separate ordinary float sum over serialized arrays supplied observations in reverse fixture order. All passed. Removing one observation and corrupting the padding of a 1,024-row batch yielded 1,010 passes, one failure, one missing and 4,711 outputs in passing fixtures. Tests checked that the corrupt value was absent from the report and console.
- `python3 -m unittest discover -s tests -p test_report_checks.py -v` passed 5/5 [report tests](../../tests/test_report_checks.py). Focused discovery also passed for accuracy, output maps, generation and reporting.
- `python3 -m unittest discover -s tests -v` passed 50/50. From experiments/phase-0, `python3 -m unittest -v test_benchmark.TestBenchmark.test_invalid_input` passed separately. The real CKKS test remained excluded under ADR 0006. No other skips.
- `python3 -m tools.validation_report build/g0-plaintext-v1` produced identical bytes to the saved pre-change report. All 1,012 fixtures and 5,736 outputs passed, with zero missing and failed fixtures. The comparator returned no regression and zero deltas.
- `python3 tools/check_gates.py` returned G0 8/9 HOLD, later gates HOLD. Plaintext readiness returned 0 and strict `--require G0` returned 1 as expected.

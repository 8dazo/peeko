# Phase C · Check synthetic plaintext observations

[ADR 0008](../decisions/0008-synthetic-observations.md) authorizes the first four features inside G0. Use a local Python 3.10+ interpreter with the standard library. Keep G0-07 paused. Use only outputs computed locally from Pico's synthetic v1 catalogue. Never supply real data, external models, code, credentials or encrypted outputs. Pico cannot establish the provenance of supplied numbers.

For the remaining four features, see [ordered batches, bundles, CI and acceptance evidence](g0-phase-c-batches.md).

## Try a passing result and a regression

From the repository root, choose a fresh directory and stop on unexpected exits. Keep receipts separately. The second check and the forward comparison deliberately exit 1.

```sh
python3 tools/check_gates.py --require-plaintext
mkdir -p build
mkdir build/phase-c
spec=examples/phase-b/single.json
python3 -m tools.pico check "$spec" examples/phase-c/passing.json --output build/phase-c/passing.json
python3 -m tools.pico check "$spec" examples/phase-c/failing.json --output build/phase-c/failing.json
python3 -m tools.pico compare build/phase-c/passing.json build/phase-c/failing.json --format text
python3 -m tools.pico compare build/phase-c/failing.json build/phase-c/passing.json --format text
```

The [passing example](../../examples/phase-c/passing.json) uses an ordinary sum of products plus bias. The [negative control](../../examples/phase-c/failing.json) adds one to its logical result. Both keep the trailing zero. These two tiny synthetic input examples are public. Generated reports stay local. For a direct summary, use `check` with `--format text`. Save default JSON for machine checks. As in [Phase B](g0-phase-b.md), `--output` publishes a new file without overwriting existing evidence.

## Synthetic observation format v1

The [parser](../../tools/observations.py) accepts a nonempty regular local UTF-8 JSON file of at most 1 MiB. Duplicate object fields, unknown fields, non-finite values, booleans in numeric fields, symlinks and malformed IDs are rejected. All four top-level fields are required.

| Field | Required value |
|---|---|
| `version` | Integer 1, independent of the workload's v1 or v2 policy |
| `generator` | `pico-plaintext-v1` |
| `workload_sha256` | Lowercase SHA-256 of the original workload file, including whitespace and final newline |
| `observations` | Array of zero or more objects with exactly `fixture` and `slots`. One per selected ID at most, in any fixture order |

Use `python3 -m tools.pico plan examples/phase-b/single.json` to obtain the workload digest and confirm resource limits. To compute your own synthetic results, export matching fixtures with `python3 -m tools.fixtures build/synthetic-inputs --dimension 8 --case signed --index 0` or use `--all` for the full suite. Each fixture has little-endian binary64 inputs. Compute each row's dot product with W and add b. Keep the generated inputs and observation files local. The [full-suite test](../../tests/test_phase_c.py) demonstrates a producer that reads only the input arrays for its calculations.

For batch size B, supply `slots` as an array of pairs `[integer_index, number]` in physical order. Indices 0 through B−1 correspond to logical rows. Include slot B for the trailing zero. Numbers are converted to finite binary64. At most B+2 pairs are parsed so one extra pair can receive a structural failure. Longer vectors are rejected. Empty observations produce missing evidence. Pico never fills omitted results with its local calculation.

## Decisions and privacy

The CLI checks authorization and the workload's static limits before reading observations or generating fixtures. The existing fixture verifier reconstructs exact rational affine references and checks the fixture layout. The [output map](../../tools/output_map.py) checks every passing vector, including padding. The inclusive bound remains `abs(observed − reference) ≤ (1 + abs(reference)) / 100000`. A vector fails at its first invalid slot. Counts refer to whole fixtures and logical outputs in passing fixtures.

| Exit | Meaning |
|---|---|
| 0 | All selected fixtures and padding pass |
| 1 | FAIL if any supplied vector fails, otherwise INCOMPLETE if any fixture is absent. LIMIT_EXCEEDED and SCOPE_REJECTED return before generation and produce no completed check record |
| 2 | Unavailable or invalid input, incompatible comparison, denied authorization, read/write error or invalid record. No result is published |

Completed records have mode `synthetic_observations_v1`, workload version and hash, the static plan, a manifest, the existing `supplied_plaintext` aggregate report, decision and a diagnostics map. No observation values, input paths or producer labels are emitted. Diagnostics contain only catalogue IDs and fixed reasons. Malformed file structure fails the whole import before checking scores.

| Reason | Meaning |
|---|---|
| `missing_fixture` | No vector supplied for this selected ID |
| `missing_slots` / `extra_slots` | Vector length disagrees with the declared layout |
| `slot_order` | Correct length but a repeated, reordered or wrong index |
| `outside_tolerance` | One or more logical or padding values failed the accuracy rule |

## Offline checks and comparisons

Use `python3 -m tools.pico verify "$spec" build/phase-c/passing.json --sha256 "$RECEIPT"` with the digest from the original save. Verification validates canonical JSON, workload binding, plan, manifest, report and diagnostics hashes, allowed IDs and categories, failed IDs and missing counts on every coverage axis. A consistent failed or incomplete record still exits 1. Single-fixture index hashes have no independent catalogue pin. A trusted receipt checks file bytes. Neither receipt nor internal consistency proves the origin of observations. To reproduce a result, retain the original synthetic observations privately and repeat `check`. Phase B `replay` regenerates local calculations only.

Compare two complete JSON check records in chronological order. They must have the same workload byte digest, plan, generator and fixture index. Different implementations can supply the two sets of observations. The CLI does not authenticate or identify the producers. Raw suite reports retain the older aggregate comparison semantics and lack missing identities. Keep the full records for Phase C.

- A new failed ID or newly missing ID signals regression even if counts stay unchanged. A missing fixture becoming a failure is new evidence of failure.
- A failed fixture becoming missing is coverage loss. Only IDs that now pass are recoveries. Changes between diagnostic categories appear separately.
- Exit 0 requires a passing candidate and no regression. An unchanged failure still exits 1. Incompatible or inconsistent evidence exits 2.

## Local verification · 11 December 2026

Base 0001366 · Darwin arm64 · CPython 3.14.7. No dependencies, spend, encrypted work or performance measurements. The example commands above produced matching source digests and verified receipts in ignored `build/phase-c/`. The forward comparison identified one new failure at `d8-b1-signed-00` with no coverage loss. Reversing the comparison identified one recovery.

| SHA-256 | Digest |
|---|---|
| Source | `8ffeb7baeb732bc69da8b2209f6cecf745d4119a5ea33d44fb7e7409a2824c4f` |
| Passing record | `16ee9fb49caed968d256a77099473e94251c6d75cd6c7f6d030ff5fc58d577f5` |
| Failing record | `6883dbf97d477eec73b67cd9524e61a89b1e8652e25e67cadc4a47bd25cbdf24` |

- `python3 -m unittest discover -s tests -p test_phase_c.py -v` passed 7/7. The independent sum over synthetic inputs passed 1,012 fixtures, 5,736 logical outputs and 1,012 padding checks against the pinned v1 suite index `da31cb37aca230e991e01d19813d262f7812db3bbefbc100bffac3d0a51b7a6e`. Swapping missing IDs within the same coverage group triggered a regression despite unchanged counts.
- `python3 -m unittest discover -s tests -p test_gates.py` passed 9/9. A missing Phase C decision blocks readiness. The limited decision cannot serve as encrypted approval.
- `python3 tools/check_gates.py` returned G0 8/9 HOLD and G1–G6 HOLD. `--require-plaintext` returned READY and `--require G0` exited 1 as expected. No checklist or signoff changes.
- Final `python3 -m unittest discover -s tests` passed 82/82. From experiments/phase-0, `python3 -m unittest -v test_benchmark.TestBenchmark.test_invalid_input` passed. The real CKKS test was excluded under G0-07. No other skips.

# Pico

**Evidence-driven confidential AI infrastructure.** Pico (formerly BlindBench) helps teams evaluate whether privacy-preserving execution is feasible for a particular ML workload before committing to deployment. Start with local FHE benchmark evidence, not a cloud or a new cryptosystem.

> Research-stage project. [G0](docs/decisions/0006-plaintext-g0.md) is on HOLD (8 of 9 verified). [Local synthetic plaintext implementation](docs/research/g0-09-decision.md) may proceed inside G0. Rights review is paused and encrypted work remains blocked. No production security claims, no validated commercial demand, no arbitrary-model or LLM support.

## Run a synthetic plaintext check

Use Python 3.10+ from the repository root. The [Phase B guide](docs/research/g0-phase-b.md) explains the specification, static limits, JSON decisions, safe export, offline verification, comparison and exact replay. The [Phase C guide](docs/research/g0-phase-c.md) covers checking locally computed synthetic outputs and comparing results. The [batch guide](docs/research/g0-phase-c-batches.md) covers multi-workload runs, offline bundle verification, exact replay and CI. No installation required.

```sh
python3 tools/check_gates.py --require-plaintext
python3 -m tools.pico list --batch 32 --format text
python3 -m tools.pico validate examples/phase-b/suite-v2.json
python3 -m tools.pico plan examples/phase-b/suite-v2.json --format text
python3 -m tools.pico run examples/phase-b/single.json --format text
python3 -m tools.pico check examples/phase-b/single.json examples/phase-c/passing.json --format text
python3 -m tools.pico batch examples/phase-c/workloads.json --format text
```

Omit `--format text` to save replayable JSON from `run`. See [replay diagnostics and limits](docs/research/g0-phase-b.md#replay-diagnostics).

## Start here
- [AGENTS.md](AGENTS.md): instructions for every coding agent.
- [Plaintext fixtures and output validation](docs/research/g0-plaintext-fixtures.md) covers local generation, [independent integrity checks](docs/research/g0-plaintext-fixtures.md#verify-a-saved-export), replay and test evidence.
- [Plaintext validation report](docs/research/g0-validation-report.md) summarizes correctness, coverage and failed synthetic fixture IDs.
- [Phase A reliability](docs/research/g0-phase-a.md) covers duplicate-safe observations, report checks and local regression comparisons.
- [Handoff](docs/HANDOFF.md): exact current state and next tasks.
- [Founder playbook](docs/FOUNDER_PLAYBOOK.md): competition, reuse, security, business model and gates.
- [Roadmap](roadmap/README.md): 56 mandatory criteria; CSV is authoritative.
- [Phase-0 experiments](experiments/phase-0/README.md): real OpenFHE CKKS smoke, historical evidence.
- [Security](SECURITY.md) and [contributing](CONTRIBUTING.md).

## Local setup (no dependencies required for repository checks)
```sh
python3 tools/check_gates.py
python3 tools/check_gates.py --require-plaintext
python3 -m unittest discover -s tests -v
```
Python 3.10+ for the administrative checker. The archived encrypted setup is historical. Use only the separately approved dependency plan after full G0 approval. A HOLD is normal and does not mean the checker failed.

## Layout
```
.agents/skills/         Repository-local agent workflows
docs/                   Playbook, research, decisions and templates
roadmap/                Gate checklist and signoffs (canonical)
experiments/phase-0/    Historical working prototype, raw synthetic evidence
examples/phase-b/       Single and full-suite plaintext specifications
tools/                  Plaintext CLI, validation and roadmap checks
tests/                  Gate and synthetic accuracy unit tests
.github/                Contribution templates and lightweight CI
```

Pico is a provisional project name; trademark and licensing clearance remain open. No new third-party code is vendored. See LICENSE-STATUS.md for reuse restrictions.

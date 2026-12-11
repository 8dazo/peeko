# Pico

**Evidence-driven confidential AI infrastructure.** Pico (formerly BlindBench) helps teams evaluate whether privacy-preserving execution is feasible for a particular ML workload before committing to deployment. Start with local FHE benchmark evidence, not a cloud or a new cryptosystem.

> Research-stage project. Gate G0 is HOLD (1 of 9 requirements verified). No production security claims, no validated commercial demand, no arbitrary-model or LLM support.

## Start here
- [AGENTS.md](AGENTS.md): instructions for every coding agent.
- [Handoff](docs/HANDOFF.md): exact current state and next tasks.
- [Founder playbook](docs/FOUNDER_PLAYBOOK.md): competition, reuse, security, business model and gates.
- [Roadmap](roadmap/README.md): 56 mandatory criteria; CSV is authoritative.
- [Phase-0 experiments](experiments/phase-0/README.md): real OpenFHE CKKS smoke, historical evidence.
- [Security](SECURITY.md) and [contributing](CONTRIBUTING.md).

## Local setup (no dependencies required for repository checks)
```sh
python3 tools/check_gates.py
python3 -m unittest discover -s tests -v
```
Python 3.10+ for the administrative checker. Real encrypted experiments have separate pinned dependencies; follow their README after G0 approval. A HOLD is normal and does not mean the checker failed.

## Layout
```
.agents/skills/         Repository-local agent workflows
docs/                   Playbook, research, decisions and templates
roadmap/                Gate checklist and signoffs (canonical)
experiments/phase-0/    Historical working prototype, raw synthetic evidence
tools/                  Dependency-free roadmap validation
tests/                  Administrative gate tests
.github/                Contribution templates and lightweight CI
```

Pico is a provisional project name; trademark and licensing clearance remain open. No new third-party code is vendored. See LICENSE-STATUS.md for reuse restrictions.

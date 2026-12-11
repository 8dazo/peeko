---
name: pico-gatekeeper
description: Use when starting a Pico task, planning work, reviewing milestones, approving a gate, or updating the handoff.
---

# Pico Gatekeeper

1. Read AGENTS.md, docs/HANDOFF.md, roadmap/README.md and run python3 tools/check_gates.py.
2. Identify earliest HOLD and a specific checklist ID. Read the matching playbook section.
3. Only advance after every required item has actual evidence and reviewer signoff. If blocked, record why and make progress on another authorized criterion in that gate. Never silently change thresholds.
4. Review artifacts, run checks, update checklist and handoff. Treat gate-checker PASS as a record check, not independent proof. Use docs/templates/gate-review.md. No fictitious review, no approval on behalf of founder.

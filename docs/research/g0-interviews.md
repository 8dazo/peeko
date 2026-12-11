# G0-02 interview plan · 2026-12-11

> Historical only. [ADR 0003](../decisions/0003-public-g0.md) supersedes these G0 instructions. No outreach or interviews.

These public sources identify places to look for practitioners. The roles and questions below are hypotheses. No participant, deployment blocker, buying intent or commitment has been confirmed. No outreach has been sent or authorized.

## Who to screen

Start with the FHE Benchmarking Suite and Ente Photos to hear both sides of a model evaluation. Check whether the project welcomes research requests and obtain founder authorization for the channel and message before contacting anyone. Do not post recruitment requests in issue trackers. Keep contact details outside Git.

| Builder source | Role to seek | Question about a past decision |
| --- | --- | --- |
| [FHE Benchmarking Suite](https://github.com/fhe-benchmarking/ml-inference) | Inference harness contributor | When did a reference workload last fail to answer a model owner's question? |
| [OpenFHE community](https://openfhe.discourse.group/) | Engineer using CKKS | What had to be rerun after the last precision change? |
| [HEIR](https://heir.dev/) | Compiler integrator | What evidence did a team need to accept generated code? |
| [Concrete ML](https://github.com/zama-ai/concrete-ml) | Model conversion engineer | How did the last conversion affect the team's accuracy decision? |
| [SecretFlow SPU](https://github.com/secretflow/spu) | Secure computation engineer | Which parties could participate in the last deployment, and why? |
| [Lattigo](https://github.com/tuneinsight/lattigo) | Library integrator | How did you estimate the cost of the last key or packing change? |

| ML source | Role to seek | Question about a past decision |
| --- | --- | --- |
| [Ente](https://github.com/ente/ente) | Photos search engineer | Which parts of search could run away from the device under the encryption policy? |
| [Immich](https://github.com/immich-app/immich) | ML service engineer | What determined where the team could process embeddings? |
| [Nextcloud Recognize](https://github.com/nextcloud/recognize) | Classification engineer | How did data access rules affect the last tagging rollout? |
| [PhotoPrism](https://github.com/photoprism/photoprism) | Image indexing engineer | What led you to accept or reject a hosted inference service? |
| [Home Assistant](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/) | Local voice pipeline engineer | Which speech processing steps had to stay local, if any? |
| [Firefox translations](https://support.mozilla.org/en-US/kb/website-translation) | Browser inference engineer | What constrained the last decision about processing page text? |

For each interview, establish the person's direct role in a recent decision. For ML teams, ask what privacy requirement actually blocked or changed deployment. Local execution alone proves no blocker. Look for a bounded scoring or embedding step and record when none exists. The photo projects share a domain, so check whether findings also hold elsewhere before generalizing. Replace unqualified leads. Count a conversation in only one cohort.

## How to run the conversation

Use a private copy of the [interview template](../templates/interview.md). Explain the purpose, who will see the notes and how long they will be kept. Ask permission before taking notes. If declined, stop note-taking and exclude the conversation from the count. Ask separately about any redacted reference. Do not request real inputs, private models or credentials.

1. **Reconstruct the decision.** What triggered it, what shipped or stopped, and when did this last happen before that? What would have happened without the privacy constraint?
2. **Trace the work.** Walk through the options in the order tried. What was measured, by whom, and what evidence changed the decision? Separate engineering hours from elapsed time and compute expense. Label estimates.
3. **Check the boundary.** Who could see inputs, weights, outputs and metadata? Who held keys? Which accuracy, latency, batch, throughput and cost limits were binding? What was the deadline?
4. **Find the buyer.** Who could approve spend, what did they approve last time, and what review was required? Keep identities private. Record unknowns.
5. **Only after the problem discussion**, ask separately for a representative public or synthetic workload with explicit use permission and for agreement to review a reproducible report. What would the reviewer check and when? Record refusals as well as commitments.

## What a reviewer should count

| Criterion | Private evidence to check |
| --- | --- |
| G0-02 | Twelve actual interviews with dated, consented notes, six builders and six ML teams. Deduplicate follow-ups by participant and check team coverage. |
| G0-03 | Group decisions by role, repeated problem and consequence. Retain counterexamples. Identify one customer profile and a budget owner who explains purchasing. |
| G0-04 | Match each permitted workload to a distinct team and the decision it represents. Check three teams and two explicit report review commitments separately. |
| G0-05 | For each of three alternatives, link a real decision to the option, constraints, outcome and participant's reason. Distinguish tried, considered and never considered. |

Probe unaided first. If needed, ask about a manual library experiment, a shared harness such as HEBench, and a hosted evaluation such as Lattica. Ask whether staying local or doing nothing solved the problem. Record only the participant's actual choices. The [playbook matrix](../FOUNDER_PLAYBOOK.md) supplies prompts, not customer evidence.

Keep the private evidence index outside Git. Use only authorized, opaque references in the roadmap. A public source, scheduled call, expression of interest or sample workload offer cannot substitute for completed evidence.

# G0-03 and G0-05 · Who needs encrypted scoring?

Reviewed 2026-12-11. **Prioritize engineers already evaluating encrypted vector scoring against server-held reference data.** The first question is whether a fixed public matrix and private input can meet a stated error, memory and latency budget as the dimension or query volume changes. Keep this a research hypothesis. The sources support a technical decision problem. They establish neither a buyer nor demand for Pico.

## Evidence and counterexamples

This is a purposive sample of public engineering accounts, project documentation and practitioner questions. Search terms included OpenFHE matrix-vector multiplication, CKKS rotation memory, on-device photo search and FHE similarity benchmarks. These sources overrepresent teams willing to publish and developers asking for help. Repeated questions are evidence of recurring topics, not counts of independent customers or frequency within a company. Source descriptions below are self-reported. No benchmarks were run.

| Source | Observed decision or problem | Implication and limit |
|---|---|---|
| [OpenFHE vector × matrix discussion](https://openfhe.discourse.group/t/is-there-a-built-in-method-to-perform-vector-matrix-multiplication/358), 2023–25 | A developer wanted an encrypted vector multiplied by a plaintext matrix. A later participant questioned the suggested method. The August 2025 response ties replication versus linear transforms to shape and context. | Closest match to Pico. Ask which layout fits a particular shape. Historical questions cannot establish a missing API today. |
| [OpenFHE memory discussion](https://openfhe.discourse.group/t/ckks-memory-issue-for-matrix-multiplication-by-256x256/1928), March 2025 | A developer concerned about GPU rotation-key memory reported splitting a 256 × 256 matrix into smaller blocks. Prefetching was another suggestion. | Record key footprint separately from compute. Different matrix operation. No verified memory saving or purchase. |
| [OpenFHE precision study request](https://openfhe.discourse.group/t/availability-of-matrix-operations-algorithms-for-benchmarking-precision-and-cpu-performance-for-ckks-bootstrapping/1117), March 2024 | The author wanted CPU time and precision for a thesis. | Similar questions can arise without deployment pressure. Exclude academic curiosity from buyer evidence. |
| [Apple Enhanced Visual Search](https://machinelearning.apple.com/research/homomorphic-encryption) | Apple needs a global landmark index. It describes 8-bit embeddings to constrain cost and latency, shard selection to reduce work, and extra privacy measures for routing. | A real reason to compute remotely. BFV, differential privacy and a relay serve different functions. A local CKKS dot product cannot validate this system. |
| [Ente Photos ML guide](https://help-content.ente.io/help/photos/features/search-and-discovery/machine-learning) | Local inference keeps analysis on user devices. Ente recommends desktop indexing for large collections and syncs encrypted indexes. | A private personal corpus can stay local. Slower mobile indexing alone is weak evidence for buying encrypted server compute. |
| [CryptoLab similarity submission](https://github.com/CryptoLabInc/fhe-benchmark-fetch-by-similarity/blob/main/submission/README.md), main, count mode | The team keeps a server loaded to amortize key and database setup. It reports separate setup, query and result costs. | Evidence for measuring reuse. Both database and query are encrypted and the output is a threshold count. This exceeds Pico's current public-weight scoring scope. |

## Why query volume changes the decision

CryptoLab reports the following on one RTX 5090 with a Threadripper PRO 9955WX and 256 GB RAM. The [count-mode table](https://github.com/CryptoLabInc/fhe-benchmark-fetch-by-similarity/blob/main/submission/README.md) uses the last query of three. These are author figures, not a latency distribution. The linked branch can change. No code, data or dependency was imported.

| Reported case | Server load once | Encrypted compute per last query | Public and evaluation keys |
|---|---:|---:|---:|
| 50,000 records × 128 | 3.06 s | 0.040 s | 3.0 GB |
| 1,000,000 records × 256 | 4.28 s | 0.193 s | 3.0 GB |

For the smaller case, dividing 3.06 by 0.040 gives 76.5. **At 77 queries per load**, the amortized load component would first fall below the reported compute component if that query time stayed constant. This illustration excludes key generation, database preparation, client work, networking and queuing. It predicts neither production latency nor Pico performance. Both size and dimension change between rows, so neither effect is isolated. Avoid ranking these results against the archived CPU smoke.

## Decision by workflow

1. **Local indexing** fits Ente's personal corpus. Screen out cases where the device already has everything it needs.
2. **Specialized private retrieval** fits Apple's global index. Reuse the [Swift PNNS implementation](https://github.com/apple/swift-homomorphic-encryption) as a design reference. Defer building retrieval, routing or a hosted service.
3. **A persistent benchmark submission** fits CryptoLab's repeated queries. Reuse the [existing harness](https://github.com/fhe-benchmarking/fetch-by-similarity) as a reference for measurement boundaries. Keep its encrypted database and matching semantics distinct from a public matrix.
4. **Manual library evaluation** is the baseline for a developer choosing a layout. Compare against [HEIR](https://heir.dev/) and the [ML inference harness](https://github.com/fhe-benchmarking/ml-inference) before proposing any new tooling. The latter documents an MNIST MLP example. It does not establish performance for a particular customer model.

These are public design choices, not three customers' procurement decisions. Procurement authority, evaluation hours, willingness to pay and repeat buying remain unknown. A technical lead is a plausible user. No budget owner is established.

## G0-08 · Can the existing report answer the question?

Desk review of the [CryptoLab submission README](https://github.com/CryptoLabInc/fhe-benchmark-fetch-by-similarity/blob/main/submission/README.md), sections on security and count-only results, against a hypothetical 128-feature public linear score. Missing means not established by those sections. No inference about other files or implementations.

| Field | What the report supplies | What remains unknown for Pico |
|---|---|---|
| Shape and output | Small case uses 128 features and returns a threshold count over encrypted records | Error on an individual public-weight score |
| Numerical accuracy | A matching threshold of 0.8 defines the task | Per-output absolute and relative errors against plaintext. The matching threshold is not an error tolerance. |
| Security | Parameter table and Lattice Estimator revision `27a581b` reported as of 2026-06-19 | Independent assessment for Pico's actual parameters and policy |
| Key bytes | Combined public and evaluation key size | Per-key breakdown for the proposed layout |
| Peak memory | Host RAM and GPU capacity | Measured peak resident and device memory |
| Cold and warm phases | Key generation, database preparation, setup and last-query stages | Distribution across fresh sessions and repeated queries |
| Reuse | Three queries in the reported run | Expected production requests per key and reload frequency |

**Decision:** Keep the upstream stage breakdown. A shared feature count does not make a threshold count an accuracy oracle for a linear score. No new benchmark platform is justified. Next compare a public-weight matrix-vector example against the missing fields before proposing any adapter. G0-08 still requires a reviewed fixture schema, tolerance, protocol, security policy and spend cap.

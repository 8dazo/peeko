# G0 public evidence review · 2026-12-11

**Recommendation: HOLD advancement.** The evidence supports investigating whether an engineer can verify every output of a small encrypted linear model within stated resource and trust limits. Existing libraries already compute the operation. Do not build a new compiler, benchmark suite or hosted service. No buyer, demand, time savings or commercial advantage is established.

Decision basis: [ADR 0003](../decisions/0003-public-g0.md). This is a desk assessment, with no interviews, outreach, downloaded models, new dependencies or encrypted runs. All upstream behavior below is source-reported or observed in source text. Branch links are mutable. Pin and recheck revisions before execution.

## G0-01 and G0-02 · Evidence quality

The [playbook matrix](../FOUNDER_PLAYBOOK.md) records more than ten alternatives. The [dated public evidence table](g0-public-evidence.md) contains six primary accounts across four source groups. Count the three OpenFHE threads as one community, Apple as one application, Ente as one application and CryptoLab as one submitter. Apple’s related papers and CryptoLab’s linked benchmark belong to their respective accounts. The additional HEIR and TenSEAL sources below are separate developer projects. This targeted sample tests whether the decision occurs. Forum participation and published successes cannot estimate its frequency. Ente shows that local indexing may be sufficient. A thesis request shows that technical interest need not imply an operational need.

## G0-03 · Target and disqualification

Target the **ML infrastructure engineer evaluating a private input against fixed public coefficients**. The decision is whether to accept a layout after a change in dimension, precision or reuse, subject to all-output accuracy, key memory and latency constraints. [OpenFHE practitioners](https://openfhe.discourse.group/t/is-there-a-built-in-method-to-perform-vector-matrix-multiplication/358) describe shape-dependent choices. [Apple](https://machinelearning.apple.com/research/homomorphic-encryption) documents changing embedding precision for communication and computation constraints. These independently motivate the tradeoff. Apple uses a different scheme and system. Neither establishes recurring purchase intent.

Disqualify cases where local processing suffices, model secrecy is required or the job needs private database retrieval. Stop the standalone tool proposal if a maintained upstream workflow can already replay the same public affine fixture, validate every output, expose parameters, key size, memory and setup versus repeated latency, and enforce the specified policy. Document that workflow instead. Stop if no permissible configuration can be evaluated under the approved cap.

## G0-04 · Three workload descriptions

| Team and public source | Inputs, weights and output | Fit and proposed synthetic analogue |
|---|---|---|
| HEIR [MLIR](https://raw.githubusercontent.com/google/heir/main/tests/Examples/common/matvec.mlir), [build rule](https://raw.githubusercontent.com/google/heir/main/tests/Examples/openfhe/ckks/halevi_shoup_matvec/BUILD), [test](https://raw.githubusercontent.com/google/heir/main/tests/Examples/openfhe/ckks/halevi_shoup_matvec/halevi_shoup_matvec_test.cpp) | Secret 16-vector, constant public 16 × 16 matrix and initial bias vector, 16 outputs. OpenFHE CKKS target. | Direct affine match. Independently generate a diagonal-plus-off-diagonal matrix, signed bias and basis vectors. Check every coordinate. Compiler execution remains G2. |
| OpenMined [TenSEAL usage example](https://github.com/OpenMined/TenSEAL#usage) | Encrypted length-5 row times a plaintext 5 × 3 matrix, three scores. Separate encrypted dot example excluded. | Direct rectangular match. Generate signed small integers with asymmetric columns to detect transposition. Shape reference only, no additional backend proposed. |
| CryptoLab [count task](https://github.com/CryptoLabInc/fhe-benchmark-fetch-by-similarity/blob/main/submission/README.md) | Encrypted 128-vector against 50,000 encrypted 128-dimensional records, output count above 0.8. No public weight matrix. | Boundary case. A generated public 128-vector and private query give one score only. Exclude encrypted database, comparison and count from Pico’s scope. |

Rights boundary for all three: use descriptions and shapes only. No permission assumed for code, constants, model files, datasets, outputs or redistribution. Generate original synthetic data. These examples are not partner workloads.

## G0-05 · Alternatives for the same decision

| Workflow | Trust and tradeoff | Decision |
|---|---|---|
| Ente-style local indexing ([guide](https://help-content.ente.io/help/photos/features/search-and-discovery/machine-learning)) | The device can see the corpus. Device resources constrain indexing. | Prefer local execution when no server-only reference is needed. No Pico job. |
| TenSEAL direct evaluation | Client owns the key, plaintext matrix visible. Its short example demonstrates the computation. No resource policy verdict appears in that example. | Sufficient for API exploration. Keep as a conceptual baseline, avoid adding another dependency. |
| HEIR-generated OpenFHE | Public constants and client decryption match. The linked test uses one basis vector, times one call with CPU clock and compares only the first result at 1e-6 absolute tolerance. | Reuse the upstream example for compiler testing later. Its single assertion cannot verify all 16 coordinates. |
| CryptoLab persistent server | Encrypted corpus and encrypted query with setup amortized over queries. Different trust and output requirements. | Reuse phase definitions from the [field comparison](g0-public-evidence.md). Exclude its timings from any direct ranking. |

The HEIR test does not report per-key bytes, peak RSS, a cold/warm distribution or independent assessment of the generated parameters. This finding is limited to the linked test. It does not establish a gap across the entire project.

### Check for duplicate work

The [OpenFHE-NumPy example](https://raw.githubusercontent.com/openfheorg/openfhe-numpy/main/examples/python/simple_matrix_vector_product.py) already compares two packing layouts and prints match and total error. Its encrypted matrix case differs from public weights. Its [README](https://github.com/openfheorg/openfhe-numpy#current-limitations) warns about single-ciphertext capacity and duplication. Reuse this packing guidance. The [HEBench frontend](https://github.com/hebench/frontend#running-a-benchmark) already orchestrates timed backend requests through a shared library. Reuse that measurement structure where compatible. Neither inspected document demonstrates the full combination of public affine replay, per-output policy, key bytes, peak RSS and cold versus repeated cost. This is an unresolved coverage question. Check the specific backend report schema before authorizing any custom reporting work.

## G0-06 through G0-09 · Earlier review status

[ADR 0006](../decisions/0006-plaintext-g0.md) now permits the [limited plaintext scope](g0-09-decision.md). The pending decision below concerns the encrypted study.

See [research controls and protocol](g0-controls.md). The [security desk review](g0-security-review.md) and [protocol review](g0-protocol.md) are complete. [Rights and naming](g0-rights.md) remain blocked. Founder decision and reviewer signoff are pending. The recommendation above is not approval. Record the actual decision, reviewer, date, scope, budget, remaining risks and stop conditions using the [gate review template](../templates/gate-review.md). A NO-GO closes this proposal without unlocking G1.

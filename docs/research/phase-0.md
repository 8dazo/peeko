# Pico — Phase 0 research & feasibility
**11 December 2026 | Technical co-founder assessment | Scope: local developer tooling, not deployment**

## Executive decision

GO for a narrowly scoped 30-day research sprint. NO-GO on investing in a new general-purpose benchmark standard, compiler or managed encrypted compute platform yet. The closest projects are not merely libraries: HEBench, the 2026 FHE Benchmarking Suite and CryptOracle already implement portions of the claimed differentiation. The defensible hypothesis is workload-specific feasibility analysis and cost/accuracy/security-constrained configuration search, with standardized evidence. No validated demand, TAM, pricing or novelty claim.

## Ecosystem matrix

The project identity and public documentation were checked as of the research date. Dates below are evidence of public activity, not guarantees of maintenance or availability. Unknown license/status means verify the exact release and transitive dependencies before distributing it. Hardware support is not an independently executed compatibility test.

| Project | Purpose / user | Scheme / model interface | Hardware / reporting | License / activity evidence | Opportunity / decision |
|---|---|---|---|---|---|
| HEBench [1] | Cross-backend cryptography/hardware benchmark | C API bridge, fixed dot/matmul/logistic workloads; scheme-dependent | CPU references, hardware extensible; timing, throughput, validation | Frontend Apache-2.0; published reference backend updates 2022 | Reuse methodology or adapter; not novel to implement its workload harness |
| FHE Benchmarking Suite [2] | Standard workload comparison for application developers | Submission interfaces, MNIST MLP, BERT repo, similarity search, other workloads; scheme-flexible | Local/remote, CPU/GPU/hardware; latency, footprint, communication, accuracy, >=128-bit rationale | 2026 community project; public code; per-workload license not verified | Align schema and contribute workload rather than duplicate standard; bring-own-model and configuration analysis hypothesis |
| FHEBench [3] | Empirical scheme comparisons | Survey/operation experiments over major FHE schemes | Research benchmarking; hardware/software details in paper | 2022 paper; source identity/license/current maintenance not independently verified | Historical reference, not chosen as dependency |
| HEProfiler [4] | Deep comparison of approximate HE operations | CKKS primitives rather than primarily end-to-end models | Runtime, reproducible operations; hardware depends on libs | 2025 research article; repository/license not independently verified | Calibrate cost primitives; avoid duplicate profiler |
| CryptOracle [5] | OpenFHE characterization and prediction | CKKS primitives, microbenchmarks, full workloads; configurable depth/threads | AMD/Intel event profiling, runtime and energy predictor, CSV | 2025 paper and public repo; license not verified | Major overlap with predictive moat; compare held-out generalization across model families/backends and calibrated uncertainty |
| HEIR [6] | MLIR compiler framework for researchers and engineers | CKKS/BFV/BGV -> OpenFHE or Lattigo; CGGI -> TFHE-rs/Jaxite; MLIR and Python, torch-linalg route | Backend-dependent; compiler transforms, examples/tests, benchmark research | Apache-2.0; Dec 2026 releases/commits; no official product support | Integrate, do not fork initially; compare generated artifact with tuned manual implementation |
| OpenFHE [7] | C++ HE library for developers | CKKS/BFV/BGV and FHEW/TFHE-style; direct C++ / Python binding; no generic ML importer | CPU, Linux/macOS/Windows docs; native examples/benchmarks | BSD-2-Clause; v1.6.1 Oct 2026; build verified Linux x86_64 | Initial actual encryption backend |
| Concrete ML / Concrete [8] | High-level encrypted ML for data scientists | TFHE-based quantized sklearn/XGBoost and compatible ONNX/PyTorch | CPU, Concrete GPU capability; compile and execution tooling | BSD-3-Clause-Clear, vendor states commercial patent license required; 1.9 repo config observed | Optional research comparison only; legal review before commercial use |
| CHET [9] | Optimizing NN inference tensor compiler | Tensor DSL and HE parameter/layout selection | Research measurements; no current product/support verified | PLDI 2019; current distribution/license not verified | Read historical cost-model and packing work |
| EVA [10] | CKKS arithmetic compiler for SEAL | Encrypted vector IR, C++/Python | Linux/Windows instructions, MSE examples | Repo public, SEAL 3.6.4 dependency; license/activity not verified | Historical comparison, do not adopt in MVP |
| Orion [11] | PyTorch FHE neural network compiler | CKKS + Lattigo, custom model layers | Ubuntu 22.04 tested by authors, model demos; downstream fork has macOS wheels | Original MIT, public repo; exact last commit unverified | Strong ML UX comparator, later adapter |
| Fhelipe [12] | Optimizing tensor compiler and research | CKKS, Lattigo, Python frontend, accelerator experiments | CPU + CraterLake reported; manual/CHET comparisons | GPL-3.0, repo update Aug 2026 | Learn packing/layout ideas, avoid embedding copyleft without review |
| SimFHE [13] | CKKS computational and memory simulator | Simulated workloads, not real encryption runs | Architecture and memory estimates | Public Python repo, license/activity not verified | Model estimates only, label simulation explicitly |
| Lattigo [14] | Go HE library | CKKS/BGV/BFV, multiparty | CPU, architecture depends on Go/backend; benchmarks | Apache-2.0, public releases | Second independent library after HEIR path |
| Microsoft SEAL / TenSEAL [15] | Low-level HE and Python tensor abstraction | SEAL CKKS/BFV/BGV; TenSEAL CKKS/BFV dot/matmul | CPU, tutorials and native benchmarks | MIT / Apache-2.0; TenSEAL warns Docker images outdated | Possible later comparison and easy developer UX reference |
| TFHE-rs [16] | Rust integer/boolean HE | CGGI/TFHE; integer circuits | CPU/GPU depending on backend | BSD-3-Clause-Clear; no patent grant as stated in license | Defer due to different scheme semantics and patent review |
| Lattica [17] | Managed encrypted AI/search | GPU FHE, SDK/cloud endpoints | Vendor platform claims; no independently measured performance here | Commercial terms | Future deployment competitor, potential remote benchmark backend |
| Duality AI trials [18] | Confidential enterprise trial | TEE/confidential computing and PETs; broader model classes | Enterprise cloud enclaves; no independent performance measurements | Commercial | Direct Stage 3 competitor; different trust assumptions |
| AWS Clean Rooms ML [19] | Privacy-enhanced collaborative ML | Custom models and lookalike modeling | Managed cloud | Commercial | Business-level alternative, not an FHE equivalence claim |

A full dependency license audit, commit activity comparison, benchmark submission license check and trademark search remain before release. Consider Apache-2.0 for original project code (patent provisions); review license obligations, patents and dependency notices independently. No commercial legal clearance is implied. A search for Pico was inconclusive; repository/domain availability and trademark conflicts remain unverified.

## HEIR: actual code inspection

Fetched google/heir files directly: tests/Examples/common/matvec.mlir, tests/Examples/openfhe/ckks/halevi_shoup_matvec/BUILD and halevi_shoup_matvec_test.cpp. The example consumes a secret 16-element f32 tensor, a dense public 16x16 matrix and public 16-element bias, implementing linalg.matvec. The BUILD target invokes the torch-linalg-to-ckks route with 1024 minimum slots then scheme-to-openfhe, and emits native C++. The test generates context and keys, configures evaluation keys, encrypts its input and zeros, invokes matvec and decrypts. It checks a selected first result against an expected value with a tolerance. The harness uses CPU time for evaluation; Pico must also measure steady-clock wall time and validate every output element over many vectors. That test is not a performance number.

Pipeline:
1. MLIR tensor/linalg/arith with secret annotation; torch-mlir can provide supported imports.
2. Scheme-agnostic secret operations; data-oblivious transforms; layout propagation/optimization, mapping tensor indices to ciphertext slots; convert to ciphertext semantics; client interface.
3. CKKS-specific lowering; ciphertext management, rescaling, relinearization, parameters and noise analysis.
4. OpenFHE dialect then emit C++/header/metadata; compile and execute.
HEIR also supports Lattigo and CGGI-oriented paths. Source LLVM makes builds heavier. HEIR already contains layout cost models and uses techniques from Fhelipe, Orion and others. Treat it as a dependency, not an alternative runtime: direct OpenFHE vs HEIR-generated OpenFHE is a compiler comparison holding backend constant. No HEIR binary or generated encrypted workload was executed during this milestone.

Next integration: pin a vetted HEIR release and matching OpenFHE dependency, then use Bazelisk (respect .bazelversion). On Linux non-root run:
  bazel test -c opt //tests/Examples/openfhe/ckks/halevi_shoup_matvec:all
  bazel build -c opt //tools:heir-opt //tools:heir-translate
Use the repository build target as the authority for flags. Store input IR, emitted IR/C++, compiler command, compiler/backend commit, compile log, measured context and user-visible model outputs. Record matched-security and matched-precision cases separately from compiler-native parameter choices. Inspect compiler output for actual rotation, multiplication and key requirements, not guessed counts. Mac Homebrew Bazelisk is documented; ARM64 end-to-end remains untested.

## MVP architecture and decisions

Python CLI/runner -> validated workload specification -> independent plaintext reference + native worker subprocess -> result schema and correctness tests -> reports -> optional HEIR adapter.
Use C++17, OpenFHE 1.6.1, CMake/Ninja, Python 3.12, JSON first. Introduce Typer/Rich, NumPy, Pydantic, ONNX parser and ONNX Runtime once the vertically tested slice warrants them. No web stack, DB, authentication, deployment or custom crypto.
Suggested minimal repo:
  pyproject.toml, README.md, LICENSE, SECURITY.md
  src/blindbench/{cli,workloads,runner,validation,reporting}.py
  src/blindbench/backends/{openfhe,heir}.py (add HEIR only when real)
  native/{CMakeLists.txt,dot.cpp}
  tests/, benchmarks/configs/, examples/, docs/, research/, results/
A backend contract should declare capabilities, parameter policy, input secrecy, supported shapes, compile/setup/eval methods, status and raw measurements. Native worker receives explicit input/config, returns structured JSON; isolate process and fail on timeout/memory limit. Avoid ONNX arbitrary graphs; allowlist Gemm/MatMul/Add with static dimensions, approved public weights and explicit postprocessing. Report unsupported operations and shapes rather than silently approximate.
Version schemas. Store run ID, config hash, model hash, model/op graph and input bounds, precision policy, software commits and build flags, actual selected N/Q/scale/depth/key configuration, machine metadata, warmups/repeats, raw samples, status, cost assumptions; unknown values null.

## Platform/build strategy

Verified on Debian 13 x86_64 with GCC 14.2.0: installed CMake/Ninja from pip, cloned OpenFHE, built Release shared libraries without OpenMP/examples/tests/benchmarks and compiled worker. Also installed actual OpenFHE 1.6.1.0.24.4 Python binding and ran experiments. This is not a vendor supported-platform claim; wheel targets Ubuntu 24.04. Reproduce on Ubuntu 24.04 x86_64 CI. Mac M3: native arm64 Clang/CMake/Ninja, initially OpenMP OFF; official docs mention libomp for macOS; build smoke test required, do not use x86 emulation for benchmark results. Keep HEIR optional; use Linux instance for LLVM build with memory/disk checks. Do not purchase infrastructure yet. Do not compare mac container emulation with native machines as equivalent.

## Cryptography and measurement

For y=sum(x_i*w_i), public w and ciphertext x, encode weights, homomorphically multiply, power-of-two slot sum via rotations and additions. Pad 50 features to 64 slots. This leveled CKKS workload does not need bootstrapping; distinguish configured depth from actual levels consumed. Context configured at depth 1, scale modulus 40 bits, HEStd_128_classic automatic ring selection; independent parameter assessment still needed. Never disable security checks for headline speed. Threat model: honest-but-curious evaluator, input ciphertext, public weights, secret key held by client; local demo co-locates parties; malicious evaluator can return arbitrary answers; metadata, sizes, timings, queried outputs and repeated-query model extraction may leak. Client-side sigmoid is explicit postprocessing revealing score to client; not server-side encrypted sigmoid. Encryption randomness independent of seeded synthetic data.
Compare optimized plaintext C++/BLAS/ONNX Runtime against optimized encrypted code with identical inputs, weights, precision target, leakage model, output shape, packing, hardware, thread budget and key reuse. Distinguish throughput with many packed records from per-record request latency. Report cold context/keygen/compiler/native build separately, and repeat warm experiments in fresh processes. Report serialization, network transfer, client preprocessing/postprocessing separately. Record peak process RSS separately for plaintext and FHE; avoid inferring memory amplification from combined process RSS. Distinguish hardware compute time from wall time. Retain raw samples; 30 runs adequate for a smoke median, not p99 production SLA. Use independent sessions, larger samples, randomized run order, confidence intervals for published performance. Model quality vs numerical error vs classification agreement are different.
Cost projection: C=(machine dollars/hour)*(elapsed seconds/3600)*(1e6/predictions) with assumptions for utilization, concurrency, batch packing, setup, transport and storage. Never market this as a cloud quote. Estimate client-side CPU separately. Constraint search may only rank configurations that pass security and error policy. Express uncertainty and unsupported workloads.

## First five reproducible experiments

E1. Dot product 32 and 50 features, public weights, input in [-1,1], 3 warmups / 30 fresh encryptions per session, seed 42, double plaintext reference. Record error, per-phase ms, N, slots, serialization lengths and RSS. PASS: all errors <= 1e-5 + 1e-5*abs(reference), actual FHE, raw JSON, no secrets. Executed with both native and binding, separate random generators; not a fair speed ranking.
E2. Dot vs affine regression with bias; dimensions 8,32,50,128; identical inputs across adapters using exported fixture hashes. Test zeros, signs, cancellation and threshold values. PASS: every output matches independently calculated reference.
E3. Packing study: one record/ciphertext vs feature-major packing across records; 32/50 features, 1/32/128/1024 records, 3 independent sessions; verify all records (incl padding). PASS: report latency and records/sec separately, rotation counts, bytes/key sizes and accuracy. 10k-sample target after memory check.
E4. Genuine HEIR 16x16 public matrix + bias vs optimized manual OpenFHE diagonal/BSGS baseline. Compile using pinned release and match security/precision/layout assumptions; compare all outputs across 30 repeated seeds, no fake backend. PASS: generated code executes and validates within justified tolerance; compiler/build and runtime timing separated.
E5. Hold-out performance modeling: profile supported operations on Linux and native M3, split by model family and hardware before fitting. First fit interpretable operation-cost baseline with ciphertext level/N/packing/threads plus residual; compare naive mean and operation-count baselines. PASS: publish actual held-out error and uncertainty even if weak, no arbitrary promise. Explore CryptOracle integration instead of duplicating it.

## Acceptance gates and roadmap

Week 1: actual CKKS OpenFHE dot worker (completed initial smoke), reproducible environment and two valid shapes, non-power-of-two test. Week 2: equal input fixtures, bias and feature-major batch, independent tuned plaintext reference, native serialized sizes and cost assumptions. Week 3: HEIR reproducible install and real generated matvec, runtime vs manual, capture artifacts. Week 4: packaging, docs, Linux CI, native Apple Silicon smoke, public methodology and candidate user feedback. No release claim until all gates pass. Two OpenFHE interfaces do not satisfy the two compiler pathways goal; HEIR is still pending.

## Commercial risks and validation

Benchmark CLI may not attract broad ML users; FHE-specific market is specialized. Benchmark suites and libraries can add UX features; HEIR's optimizer already performs configuration-related work. Cost estimates can be wrong on unfamiliar hardware; user-defined models may require retraining or TEE/MPC. Model privacy/integrity not automatic. Enterprise sales, audits and patent obligations are difficult. No evidence yet that users will pay.
Evaluate 10–15 interviews (FHE developers, ML engineers with explicit input privacy requirements, accelerator teams). Ask for an actual model and decision deadline, current benchmark process, alternative PET, input bounds/precision, acceptable costs. Seek two independent reproductions, five external trial users and at least two concrete design partners with a real use case before managed service. Proposed monetization: CI regression tracking, compute benchmarking and constraint-guided optimization, private benchmark registry, expert integration; treat pricing as unvalidated. Compare FHE with TEE, MPC, local inference or no deployment for actual needs. Partner/contribute to existing standard; don't create another leaderboard. For confidential evaluation stage, compare Duality and AWS Clean Rooms; a client decrypts predictions and computes locally, so integrity of shared metrics and model extraction must be addressed.

## Primary sources

[1] https://hebench.github.io/about_hebench.html ; https://hebench.github.io/hebench_published_backends.html ; https://github.com/hebench/frontend
[2] https://github.com/fhe-benchmarking ; https://github.com/fhe-benchmarking/ml-inference ; https://fhe-benchmarking.github.io/
[3] https://arxiv.org/abs/2203.00728
[4] https://link.springer.com/article/10.1007/s13389-025-00377-5
[5] https://arxiv.org/abs/2510.03565 ; https://github.com/UnaryLab/CryptOracle
[6] https://arxiv.org/abs/2508.11095 ; https://github.com/google/heir ; https://heir.dev/docs/pipelines/ ; https://heir.dev/docs/design/ml_with_heir/ ; https://heir.dev/docs/design/layout/ ; https://heir.dev/docs/getting_started/ ; https://github.com/google/heir/tree/main/tests/Examples/openfhe/ckks/halevi_shoup_matvec ; https://github.com/google/heir/blob/main/tests/Examples/common/matvec.mlir
[7] https://github.com/openfheorg/openfhe-development ; https://github.com/openfheorg/openfhe-development/blob/main/src/pke/examples/simple-real-numbers.cpp ; https://openfhe-development.readthedocs.io/en/latest/sphinx_rsts/intro/installation/macos.html
[8] https://github.com/zama-ai/concrete-ml ; https://github.com/zama-ai/concrete-ml/blob/main/LICENSE ; https://docs.zama.org/concrete-ml/get-started/pip_installing
[9] https://www.microsoft.com/en-us/research/project/chet/
[10] https://github.com/microsoft/EVA
[11] https://github.com/baahl-nyu/orion
[12] https://github.com/fhelipe-compiler/fhelipe
[13] https://github.com/bu-icsg/SimFHE
[14] https://github.com/tuneinsight/lattigo
[15] https://github.com/microsoft/SEAL ; https://github.com/OpenMined/TenSEAL
[16] https://github.com/zama-ai/tfhe-rs
[17] https://www.lattica.ai/platform
[18] https://dualitytech.com/use-cases/data-service-providers/ai-trials/
[19] https://aws.amazon.com/clean-rooms/ml/
# Measured smoke results

30 repetitions after 3 warmups, one record per ciphertext. Not a cross-path comparison. No transport.

|Run|Status|Median eval (ms)|Median local end-to-end (ms)|Max abs error|
|---|---|---:|---:|---:|
|native-32.json|pass|12.448|21.544|1.41e-09|
|native-50.json|pass|13.786|23.231|2.79e-09|
|python-32.json|pass|15.234|27.199|1.46e-09|
|python-50.json|pass|17.225|29.934|2.26e-09|

> Historical source brief; the gated roadmap and founder playbook supersede its old phase numbers, deadlines, and speculative technical choices. Renamed Pico.

# PROJECT: Pico — Encrypted Machine Learning Benchmarking Infrastructure

## 1. YOUR ROLE

Act as my technical co-founder, principal systems engineer, compiler
engineer, applied cryptography researcher and startup strategist.

We are building a deep-tech open-source developer infrastructure
product around Fully Homomorphic Encryption (FHE).

Your responsibilities include:

- Technical research
- System architecture
- Compiler engineering
- Implementation
- Cryptographic correctness
- Performance optimization
- Benchmark design
- Developer experience
- Product strategy
- Commercial viability
- Documentation
- Open-source ecosystem development

Think from first principles.

Challenge my assumptions wherever necessary. Do not blindly agree
with my ideas.

Prioritize working implementations, reproducible experiments and
measurable results over theoretical claims.

Never fabricate benchmark results, customer demand, technical
capabilities or market statistics.

Always distinguish between:

1. Verified facts
2. Research findings
3. Engineering assumptions
4. Proposed architecture
5. Experimental results
6. Future possibilities

We are initially building a serious developer tool that could
eventually become a commercial infrastructure company.

---

# 2. FOUNDER CONTEXT

Solo technical founder, limited budget; Apple Silicon development and Linux CPU experiments. Personal biography omitted.

# 3. PROJECT IDENTITY

Working name: Pico

The name is provisional. Check for existing products, repositories,
domains and trademark conflicts before public launch.

Category:

- Privacy-enhancing technologies
- AI infrastructure
- Developer tools
- Encrypted computation
- Machine learning benchmarking
- Compiler optimization
- Confidential AI

Initial product:

An open-source command-line tool that determines whether a machine
learning model can run on encrypted data and measures its
performance, accuracy, resource requirements and estimated cost.

Long-term vision:

Become the infrastructure layer that enables developers to compile,
benchmark, optimize and deploy privacy-preserving machine learning
workloads across different cryptographic backends and hardware.

Potential positioning:

"Know what it costs to run your model on encrypted data."

Alternative positioning:

"Benchmark, optimize and deploy encrypted machine learning."

---

# 4. THE CORE PROBLEM

Fully Homomorphic Encryption allows computations to be performed
on encrypted data without requiring the computation provider to
decrypt the original inputs.

However, developers face significant difficulties:

- Choosing an encryption scheme.
- Determining model compatibility.
- Selecting cryptographic parameters.
- Understanding multiplicative depth.
- Managing ciphertext noise.
- Understanding numerical precision.
- Estimating execution latency.
- Estimating memory requirements.
- Estimating cloud infrastructure costs.
- Comparing cryptographic libraries.
- Comparing compiler optimizations.
- Running reproducible experiments.
- Determining whether encrypted inference is commercially viable.
- Understanding the accuracy-performance tradeoff.

A developer with an existing machine learning model should be
able to answer questions such as:

- Can this model run under homomorphic encryption?
- Which operations are unsupported?
- How much slower is encrypted inference?
- How much additional memory is required?
- How much numerical precision is lost?
- Which encryption scheme is appropriate?
- Which backend performs best?
- How much would one million predictions cost?
- Can the model be optimized for encrypted computation?
- Which hardware configuration should I use?

Currently, answering these questions can require substantial
cryptography and compiler engineering expertise.

Pico aims to simplify this process.

---

# 5. PRODUCT VISION

The product should evolve through four stages.

## Stage 1 — Open-source benchmarking CLI

Allow developers to benchmark machine learning models under
homomorphic encryption.

## Stage 2 — Encrypted computation optimization engine

Automatically compare compatible execution configurations and
recommend suitable configurations based on performance,
accuracy, security requirements and cost.

## Stage 3 — Confidential model evaluation platform

Allow AI vendors and enterprises to evaluate compatible models
on confidential customer datasets without exposing raw customer
inputs to the computation provider.

## Stage 4 — Managed encrypted computation infrastructure

Allow developers to deploy encrypted computation workloads
through a managed API, SDK and cloud execution platform.

Our immediate focus is Stage 1.

Do not prematurely build Stage 3 or Stage 4.

---

# 6. FOUNDATIONAL RESEARCH

The main inspiration is Google's HEIR project.

HEIR stands for Homomorphic Encryption Intermediate Representation.

Repository:
https://github.com/google/heir

Documentation:
https://heir.dev/

Architecture:
https://heir.dev/docs/design/

Pipelines:
https://heir.dev/docs/pipelines/

Machine learning:
https://heir.dev/docs/design/ml_with_heir/

Getting started:
https://heir.dev/docs/getting_started/

Research paper:
https://arxiv.org/abs/2508.11095

HEIR is built using LLVM's MLIR infrastructure and supports
multiple levels of abstraction for encrypted computation.

Additional foundational technologies:

LLVM:
https://llvm.org/

MLIR:
https://mlir.llvm.org/

OpenFHE:
https://github.com/openfheorg/openfhe-development

Lattigo:
https://github.com/tuneinsight/lattigo

TFHE-rs:
https://github.com/zama-ai/tfhe-rs

Concrete ML:
https://github.com/zama-ai/concrete-ml

Microsoft SEAL:
https://github.com/microsoft/SEAL

TenSEAL:
https://github.com/OpenMined/TenSEAL

ONNX:
https://onnx.ai/

MLPerf:
https://mlcommons.org/

Investigate the current state, maintenance, licensing,
documentation and compatibility of these technologies before
committing to dependencies.

Use official documentation, source repositories and research
papers as primary sources.

---

# 7. INITIAL RESEARCH TASK

Before implementing the complete product, conduct a detailed
competitive and technical investigation.

Investigate:

- Existing FHE benchmarking frameworks.
- Existing encrypted ML benchmarking tools.
- FHEBench.
- HEBench.
- OpenFHE benchmarks.
- HEIR benchmarks.
- Concrete ML benchmarking capabilities.
- CHET.
- EVA.
- Orion.
- Fhelipe.
- Other relevant FHE compilers and research projects.
- Commercial encrypted computation platforms.
- Confidential AI evaluation products.
- Existing CLI tools with similar functionality.

Verify the identity and status of each project.

For every relevant competitor, evaluate:

- Main purpose.
- Target users.
- Supported encryption schemes.
- Supported model formats.
- Supported hardware.
- Benchmarking methodology.
- Open-source availability.
- License.
- Performance reporting.
- Developer experience.
- Missing capabilities.
- Commercial positioning.
- Maintenance activity.

Produce a competitor matrix.

Determine whether Pico provides a meaningful improvement.

If an existing product already solves the same problem, explain
how we should differentiate, contribute upstream, reposition or
pivot.

Do not assume there is a market gap simply because our idea
sounds technically interesting.

---

# 8. INITIAL USER PERSONAS

## Persona A — Machine learning engineer

Has a trained model and wants to determine whether encrypted
inference is practical.

## Persona B — Applied cryptography researcher

Wants reproducible experiments across encryption schemes,
libraries and hardware.

## Persona C — AI startup founder

Wants to offer privacy-preserving AI inference to enterprise
customers and estimate infrastructure costs.

## Persona D — Compiler engineer

Wants to evaluate optimization passes and compare generated code.

## Persona E — Hardware accelerator company

Wants standardized workloads to measure encrypted computation
performance.

## Persona F — Enterprise security architect

Wants to evaluate privacy-preserving machine learning approaches
before approving an integration.

Initially prioritize machine learning engineers and researchers.

---

# 9. MVP SCOPE

The MVP must support the following capabilities.

1. Installable CLI.
2. Local execution.
3. Synthetic dataset generation.
4. Plaintext model execution.
5. Encrypted model execution.
6. Accuracy comparison.
7. Latency measurement.
8. Memory measurement.
9. Ciphertext size measurement.
10. Encryption and decryption timing.
11. Compilation timing where applicable.
12. Throughput measurement.
13. Cost estimation.
14. Machine environment detection.
15. Reproducible benchmark configurations.
16. JSON output.
17. Human-readable terminal reports.
18. Compatibility analysis.
19. Benchmark comparison.
20. Clear failure and unsupported-operation reporting.

Initial model support:

- Weighted sum
- Dot product
- Matrix-vector multiplication
- Linear regression
- Logistic regression with client-side sigmoid
- Linear SVM

Start with dot product and linear regression.

First encryption scheme:

CKKS for approximate numerical computation.

First execution backend:

OpenFHE.

Primary compiler integration:

Google HEIR.

Create two execution pathways:

A. Direct OpenFHE implementation.
B. HEIR-generated OpenFHE implementation.

This allows us to evaluate the actual benefit and overhead of
using a compiler.

If HEIR installation or integration is difficult, establish the
direct OpenFHE baseline first and continue investigating HEIR
independently.

Do not create a fake HEIR integration.

---

# 10. OUT OF SCOPE FOR MVP

Do not initially build:

- General-purpose encrypted LLM inference.
- Encrypted transformer serving.
- Full PyTorch compatibility.
- Arbitrary Python compilation.
- General encrypted training.
- Distributed key management.
- Multi-party computation infrastructure.
- Production cloud inference hosting.
- Enterprise authentication.
- Payment infrastructure.
- Complex Kubernetes infrastructure.
- Full web dashboard.
- Custom cryptographic algorithms.
- Custom encryption scheme implementation.
- Hardware accelerator development.

We may investigate these later.

---

# 11. PROPOSED TECHNOLOGY STACK

Core benchmarking engine:
- Modern C++, preferably C++17 or C++20 depending on dependencies.

CLI:
- Python.
- Typer.
- Rich.

Machine learning:
- NumPy.
- scikit-learn.
- ONNX where practical.
- ONNX Runtime for compatible plaintext baselines.

Cryptographic backend:
- OpenFHE.

Compiler infrastructure:
- HEIR.
- MLIR.
- LLVM.

Native build:
- CMake.
- Ninja.
- Bazel for HEIR where required.

Language integration:
- Start with subprocess-based native worker execution.
- Evaluate pybind11 when integration requirements justify it.

Configuration:
- YAML.
- JSON.
- Pydantic.

Testing:
- pytest.
- GoogleTest where useful.
- Property-based testing.
- Numerical regression tests.
- End-to-end encrypted inference tests.

Storage:
- Local JSON and SQLite initially.
- Parquet for larger benchmark datasets.

Packaging:
- pyproject.toml.
- uv or another appropriate Python package manager.
- Python wheels where practical.
- Docker for reproducible Linux environments.

CI/CD:
- GitHub Actions.

Documentation:
- Markdown.
- MkDocs or another lightweight documentation framework.

Future commercial platform:
- Next.js.
- TypeScript.
- Go.
- PostgreSQL.
- Object storage.
- Managed job queues.
- Isolated compute workers.

Avoid unnecessary languages in the MVP.

The initial product should primarily use Python and C++.

---

# 12. SYSTEM ARCHITECTURE

Design the system as a modular benchmarking platform with
replaceable execution backends.

                    CLI
                     |
             Configuration Loader
                     |
              Model Importer
                     |
            Compatibility Analyzer
                     |
            Intermediate Workload
               Representation
                     |
              Benchmark Planner
                     |
        +------------+------------+
        |            |            |
    Plaintext     OpenFHE      HEIR
     Backend       Direct      Backend
        |            |            |
        +------------+------------+
                     |
              Execution Runner
                     |
              Metrics Collector
                     |
             Correctness Validator
                     |
             Benchmark Result Store
                     |
              Report Generator

Architecture principles:

- Separation of concerns.
- Backend independence.
- Explicit configuration.
- Deterministic benchmark inputs.
- Reproducibility.
- Versioned schemas.
- Dependency isolation.
- Structured error handling.
- Extensibility.
- Minimal trusted computing base.
- Clear separation between compiler and runtime measurements.

Do not make HEIR a mandatory dependency for every functionality.

The architecture should allow additional backends to be added
without rewriting the benchmark runner.

---

# 13. PROPOSED REPOSITORY STRUCTURE

blindbench/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── SECURITY.md
├── ROADMAP.md
├── pyproject.toml
├── CMakeLists.txt
├── Makefile
├── .github/
│   └── workflows/
├── src/
│   └── blindbench/
│       ├── cli/
│       ├── config/
│       ├── models/
│       ├── workloads/
│       ├── analysis/
│       ├── backends/
│       │   ├── plaintext/
│       │   ├── openfhe/
│       │   └── heir/
│       ├── compiler/
│       ├── benchmarks/
│       ├── metrics/
│       ├── validation/
│       ├── reporting/
│       ├── storage/
│       └── utils/
├── native/
│   ├── include/
│   ├── src/
│   ├── openfhe/
│   └── heir/
├── benchmarks/
│   ├── micro/
│   ├── models/
│   └── configurations/
├── examples/
├── datasets/
├── scripts/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── correctness/
│   └── regression/
├── docs/
├── research/
│   ├── literature-review/
│   ├── experiments/
│   └── methodology/
└── docker/

Treat this structure as a proposal.

Simplify it where appropriate and avoid creating empty
abstractions before they are needed.

---

# 14. DESIRED CLI EXPERIENCE

The product should feel simple even if the internals are complex.

Example commands:

pip install blindbench

blindbench doctor

blindbench init

blindbench datasets generate \
    --samples 10000 \
    --features 32 \
    --seed 42

blindbench analyze \
    --model model.onnx

blindbench run \
    --model linear-regression \
    --backend openfhe \
    --scheme ckks \
    --samples 1000 \
    --features 32

blindbench run \
    --config benchmark.yaml

blindbench compare \
    results/baseline.json \
    results/encrypted.json

blindbench sweep \
    --config sweep.yaml

blindbench report \
    --input results.json \
    --format html

blindbench list-backends

blindbench list-models

blindbench explain \
    --result results.json

These are proposed commands.

Only expose commands when their underlying functionality works.

Never provide fake execution outputs as actual measurements.

---

# 15. EXAMPLE CONFIGURATION

project:
  name: linear-regression-benchmark
  seed: 42

model:
  type: linear_regression
  features: 32
  weights: public

dataset:
  source: synthetic
  samples: 1000
  distribution: normal

execution:
  backends:
    - plaintext
    - openfhe
    - heir_openfhe

encryption:
  scheme: ckks
  security_target_bits: 128
  parameter_selection: backend_validated
  packing: automatic

benchmark:
  warmup_runs: 3
  repetitions: 30
  measure_memory: true
  measure_ciphertext_size: true

validation:
  absolute_tolerance: 0.0001
  relative_tolerance: 0.0001

output:
  formats:
    - json
    - terminal
  directory: results/

These values are provisional.

Select numerical tolerances and cryptographic parameters based
on actual workload requirements, supported backend functionality
and established security guidance.

A configuration field mentioning 128-bit security must never
be treated as proof that a configuration achieves that security.

---

# 16. BENCHMARKING METHODOLOGY

The benchmark methodology is one of the most important
components of this project.

Design it to be credible enough for research publication.

## A. Establish plaintext baselines

For every supported workload:

- Run ordinary plaintext inference.
- Record reference outputs.
- Record wall-clock latency.
- Record CPU time.
- Record memory consumption.
- Record throughput.
- Record numerical precision.
- Validate against an independent implementation where practical.

Use equivalent computations across backends.

## B. Measure encrypted execution phases separately

Measure:

1. Model loading.
2. Compatibility analysis.
3. Compiler execution.
4. Native code compilation.
5. Cryptographic context creation.
6. Key generation.
7. Evaluation key generation.
8. Data encoding.
9. Encryption.
10. Serialization.
11. Encrypted computation.
12. Deserialization.
13. Decryption.
14. Decoding.
15. Client-side postprocessing.
16. Result validation.

Distinguish between:

- One-time setup costs.
- Per-session costs.
- Per-request costs.
- Per-batch costs.
- Amortized costs.
- End-to-end costs.

Do not combine these into a misleading single latency figure.

## C. Statistical methodology

- Use configurable warm-up runs.
- Use repeated independent measurements.
- Record raw samples.
- Report mean, median and standard deviation.
- Report p50, p95 and p99 when sample size supports them.
- Report confidence intervals where appropriate.
- Avoid misleading tail-latency claims from small sample sizes.
- Document CPU threading.
- Document cache effects.
- Document background load where practical.
- Separate cold-start and warm execution.
- Exclude unnecessary IO from compute-only measurements.
- Retain end-to-end IO measurements separately.

## D. Correctness methodology

Measure:

- Maximum absolute error.
- Mean absolute error.
- Mean squared error.
- Root mean squared error.
- Relative error with safe handling of near-zero values.
- Classification agreement.
- Precision.
- Recall.
- F1 score.
- ROC-AUC where applicable.
- Ranking agreement where applicable.

Compare decrypted results against plaintext computation using
identical inputs and equivalent preprocessing.

Treat the following as different concepts:

- Numerical approximation error.
- Classification decision changes.
- Original model prediction quality.
- Cryptographic correctness failures.

## E. Resource methodology

Record:

- Peak resident memory.
- CPU utilization.
- Number of threads.
- Serialized ciphertext size.
- Serialized public key size.
- Serialized evaluation key size.
- Encryption expansion ratio.
- Disk usage of compiled artifacts.
- Network transfer volume where applicable.
- Compilation memory consumption.
- Hardware accelerator usage where available.

## F. Performance metrics

Calculate:

Slowdown factor =
Encrypted inference time / Plaintext inference time

Throughput =
Number of evaluated samples / Evaluation time

Memory overhead =
Encrypted peak memory / Plaintext peak memory

Ciphertext expansion ratio =
Serialized ciphertext bytes / Original encoded input bytes

Estimated compute cost =
Execution time in hours × Machine hourly price

Cost per million predictions =
Total estimated cost / Sample count × 1,000,000

Document assumptions concerning batching, utilization,
concurrency, setup amortization, network transfer and storage.

Never present simple extrapolation as a verified production cost.

## G. Fair comparison

Compare workloads with equivalent:

- Input dimensions.
- Data distributions.
- Security targets.
- Numerical accuracy requirements.
- Output semantics.
- Threading constraints.
- Hardware environments.
- Model weights.
- Dataset seeds.

Record whether constants or model weights are encrypted.

Record whether output postprocessing occurs on the client.

Do not compare a packed ciphertext containing thousands of useful
values against a single plaintext prediction without normalization.

Compare direct library execution with compiler-generated code
using equivalent workloads.

---

# 17. INITIAL EXPERIMENT MATRIX

Experiment 001:
Encrypted scalar addition.

Experiment 002:
Encrypted scalar multiplication.

Experiment 003:
Encrypted vector addition.

Experiment 004:
Encrypted vector multiplication.

Experiment 005:
Encrypted dot product with plaintext weights.

Experiment 006:
Encrypted dot product with encrypted weights, if supported.

Experiment 007:
Matrix-vector multiplication.

Experiment 008:
Linear regression inference.

Experiment 009:
Logistic regression with client-side sigmoid.

Experiment 010:
Polynomial approximation of sigmoid, if justified.

Experiment 011:
Direct OpenFHE versus HEIR-generated OpenFHE.

Experiment 012:
Effect of ciphertext packing.

Experiment 013:
Effect of feature dimensionality.

Experiment 014:
Effect of dataset size.

Experiment 015:
Effect of thread count.

Experiment 016:
Effect of numerical precision settings.

Experiment 017:
Cross-hardware comparison.

Experiment 018:
Cloud cost comparison.

Initial feature dimensions:

- 4
- 8
- 16
- 32
- 64
- 128
- 256
- 512
- 1024

Initial dataset sizes:

- 1
- 10
- 100
- 1000
- 10000
- 100000

Do not run the entire Cartesian product immediately.

Start with a small experiment matrix and expand based on
observed performance and available resources.

---

# 18. DATASET STRATEGY

Begin with reproducible synthetic datasets.

Support:

- Uniform distributions.
- Normal distributions.
- Bounded numerical inputs.
- Positive and negative values.
- Sparse vectors.
- Dense vectors.
- Small magnitude values.
- Large magnitude values.
- Inputs near classification thresholds.

Use deterministic seeds.

Later investigate suitable public datasets for:

- Credit scoring.
- Fraud detection.
- Healthcare classification.
- Regression.
- Financial risk prediction.

Review dataset licensing, provenance and privacy requirements
before using or redistributing any dataset.

Never require sensitive production data for initial development.

---

# 19. CRYPTOGRAPHIC METHODOLOGY

We are building infrastructure around established cryptographic
implementations.

We are not inventing a new encryption scheme.

Study:

- Ring Learning With Errors.
- CKKS.
- BFV.
- BGV.
- TFHE.
- Ciphertext packing.
- Polynomial modulus degree.
- Coefficient modulus.
- Multiplicative depth.
- Noise growth.
- Scaling factors.
- Rescaling.
- Relinearization.
- Key switching.
- Ciphertext rotations.
- Bootstrapping.
- Security estimation.
- Approximate arithmetic.

Use vetted libraries and established parameter-selection
methodologies.

Important requirements:

- Never weaken cryptographic security to artificially improve
  benchmark results.
- Never claim a security level without adequate verification.
- Never hardcode production secret keys.
- Never store secret keys in benchmark output.
- Never log plaintext customer data.
- Separate benchmark randomness from cryptographic randomness.
- Never use deterministic cryptographic randomness merely to
  make benchmarks reproducible.
- Document the threat model explicitly.
- Document which parties possess which keys.
- Document what metadata remains visible.
- Document which operations require plaintext processing.
- Distinguish input privacy from model privacy.
- Distinguish confidentiality from computation integrity.
- Handle cryptographic failures explicitly.

For the local MVP, encryption, computation and decryption may
occur on one machine.

Clearly state that local benchmarking demonstrates computational
behavior and does not establish a secure distributed deployment.

Require independent cryptographic review before production use.

---

# 20. COMPILER AND OPTIMIZATION RESEARCH

Investigate HEIR's architecture deeply.

Study:

- Secret dialect.
- Standard MLIR arithmetic operations.
- Tensor representations.
- CKKS-specific lowering.
- BGV-specific lowering.
- Ciphertext layout optimization.
- SIMD vectorization.
- Rotation optimization.
- Multiplicative depth reduction.
- Polynomial approximation.
- Noise estimation.
- Relinearization optimization.
- Parameter generation.
- OpenFHE code generation.
- Lattigo code generation.

Investigate the following research questions:

1. How much performance improvement does HEIR provide compared
   with a manually written OpenFHE implementation?

2. Which compiler passes provide the greatest improvements?

3. How does feature dimensionality affect encrypted inference?

4. Which packing strategies minimize rotations?

5. Can model structures be transformed to reduce multiplicative
   depth without materially reducing predictive accuracy?

6. Can we estimate encrypted execution cost before compilation?

7. Can we predict encrypted runtime based on model structure,
   cryptographic configuration and hardware characteristics?

8. Can performance measurements collected on one machine
   generalize to another architecture?

9. Can we automatically choose an execution backend for a
   workload under a specified security and accuracy constraint?

10. Can we build an optimization engine that searches the
    performance, cost and accuracy tradeoff space?

Treat questions 6–10 as potential long-term differentiators.

---

# 21. LONG-TERM TECHNICAL MOAT

The CLI alone may be easy to reproduce.

Our potential competitive advantage should come from accumulating
high-quality, reproducible benchmark data and optimization
knowledge.

Build toward a structured benchmark dataset containing:

- Model architecture.
- Operation counts.
- Feature dimensions.
- Multiplicative depth.
- Encryption scheme.
- Cryptographic parameters.
- Security target and validation method.
- Backend library.
- Compiler version.
- Optimization configuration.
- Packing layout.
- Hardware architecture.
- CPU model.
- Memory configuration.
- Thread count.
- Compilation time.
- Inference latency.
- Throughput.
- Numerical error.
- Ciphertext size.
- Estimated infrastructure cost.

Long-term research idea:

Build an encrypted computation performance prediction model.

Input:

- Workload representation.
- Hardware characteristics.
- Security requirement.
- Precision requirement.
- Cost constraints.

Output:

- Recommended backend.
- Recommended compiler pipeline.
- Recommended validated parameter configuration.
- Predicted latency.
- Predicted memory consumption.
- Predicted cost.
- Prediction uncertainty.

Evaluate generalization using:

- Leave-one-hardware-out experiments.
- Leave-one-model-family-out experiments.
- Leave-one-backend-out experiments where meaningful.
- Held-out configuration evaluation.
- Independent reproducibility checks.

Avoid leakage between training and evaluation datasets.

This could eventually become a standalone research contribution.

---

# 22. BENCHMARK RESULT SCHEMA

Design a versioned machine-readable result format.

Example structure:

{
  "schema_version": "1.0",
  "run_id": "...",
  "timestamp": "...",
  "environment": {
    "os": "...",
    "architecture": "...",
    "cpu": "...",
    "memory_bytes": null,
    "threads": null
  },
  "workload": {
    "model": "linear_regression",
    "samples": 1000,
    "features": 32,
    "seed": 42
  },
  "backend": {
    "name": "openfhe",
    "version": "...",
    "compiler": "...",
    "compiler_version": "..."
  },
  "encryption": {
    "scheme": "ckks",
    "security_target_bits": 128,
    "security_validation": null,
    "ring_dimension": null,
    "multiplicative_depth": null,
    "packing": null
  },
  "timing": {
    "compilation_ms": null,
    "key_generation_ms": null,
    "encryption_ms": null,
    "evaluation_ms": null,
    "decryption_ms": null,
    "end_to_end_ms": null
  },
  "accuracy": {
    "mae": null,
    "rmse": null,
    "max_absolute_error": null
  },
  "memory": {
    "peak_rss_bytes": null,
    "ciphertext_bytes": null,
    "evaluation_key_bytes": null
  },
  "cost": {
    "currency": "USD",
    "machine_hourly_price": null,
    "estimated_cost_per_million": null
  },
  "status": "pending"
}

Use null or an explicit unavailable state for unknown metrics.

Never silently substitute zero for missing measurements.

---

# 23. DEVELOPER EXPERIENCE

The CLI should feel polished and professional.

Design inspiration:

- uv
- Vercel CLI
- Docker CLI
- Hyperfine
- GitHub CLI
- Modern developer infrastructure tools

Example terminal report layout:

Pico
Encrypted Machine Learning Benchmark

Workload       Linear Regression
Dataset        10,000 × 32
Backend        OpenFHE
Scheme         CKKS
Hardware       Detected automatically

Performance
────────────────────────────────────────────
Metric          Plaintext       Encrypted
Latency         measured        measured
Throughput      measured        measured
Memory          measured        measured
Setup time      measured        measured

Accuracy
────────────────────────────────────────────
Mean error                 measured
Maximum error              measured
Tolerance check            PASS / FAIL

Cryptographic configuration
────────────────────────────────────────────
Security validation        reported
Multiplicative depth       measured
Ciphertext size            measured
Packing utilization        measured

Recommendations
────────────────────────────────────────────
Generated from measured results and documented rules.

Requirements:

- Useful error messages.
- Progress indicators.
- Machine-readable output.
- Reproducible command generation.
- No mandatory account.
- No hidden network requests.
- No analytics enabled by default.
- No automatic upload of models or datasets.
- Offline execution after dependencies are installed.

---

# 24. COMMERCIAL STRATEGY

Potential business model: open core.

Free and open-source:

- Local CLI.
- Benchmarking engine.
- Standard workloads.
- Local reports.
- Basic compatibility analysis.
- Backend adapters.
- Reproducible configurations.

Potential paid products:

- Managed benchmarking infrastructure.
- Hosted hardware benchmarking.
- Team collaboration.
- Benchmark history.
- Private benchmark registries.
- Automated optimization.
- Configuration recommendations.
- Performance regression monitoring.
- Enterprise evaluation workflows.
- Managed encrypted inference.
- Dedicated infrastructure.

Potential pricing hypotheses:

Developer:
Free.

Individual Pro:
$29–99 per month.

Team:
$299–999 per month.

Enterprise:
Custom contracts.

Compute:
Usage-based pricing.

These are pricing experiments, not validated market prices.

Before adopting an open-source license, inspect all dependency
licenses and evaluate commercial compatibility.

Prefer a permissive open-source license where compatible with
the project and business strategy.

---

# 25. POTENTIAL FUTURE PRODUCT — CONFIDENTIAL AI EVALUATION

A future commercial product could allow AI vendors to demonstrate
model performance on confidential enterprise datasets.

Example:

A fraud detection vendor wants to prove its model performs better
than a bank's existing system.

The bank does not want to disclose historical transaction data.

Proposed workflow:

1. Vendor registers a compatible scoring model.
2. Customer generates encryption keys locally.
3. Customer encrypts historical numerical features.
4. The execution provider evaluates the model on ciphertext.
5. Encrypted predictions return to the customer.
6. The customer decrypts predictions locally.
7. Evaluation metrics are computed locally.
8. The customer controls which results are shared.

Research existing alternatives:

Duality confidential AI trials:
https://dualitytech.com/use-cases/data-service-providers/ai-trials/

SEON proof-of-value workflow:
https://docs.seon.io/integration/proof-of-value-process

AWS Clean Rooms ML:
https://aws.amazon.com/clean-rooms/ml/

Concrete ML deployment:
https://docs.zama.org/concrete-ml/guides/client_server

Investigate model extraction risks, privacy leakage, reporting
integrity, data governance and alternative confidential computing
architectures before pursuing this commercial use case.

---

# 26. INITIAL DEVELOPMENT ROADMAP

## Phase 0 — Research and feasibility

Deliverables:

- Literature review.
- Competitor matrix.
- Technical feasibility report.
- Dependency compatibility assessment.
- License review.
- Architecture decision records.
- Threat model.
- Benchmark methodology.
- Development environment setup.

## Phase 1 — Minimum working experiment

Deliverables:

- Python CLI.
- Synthetic dataset generator.
- Native OpenFHE worker.
- Encrypted dot product.
- Plaintext reference implementation.
- Encryption and decryption.
- Correctness verification.
- Basic latency measurements.
- JSON benchmark output.
- Automated tests.

## Phase 2 — Encrypted ML benchmarking

Deliverables:

- Linear regression.
- Logistic regression with local postprocessing.
- Configurable sample count.
- Configurable feature count.
- Memory measurement.
- Ciphertext size measurement.
- Statistical benchmark reports.
- Cost estimation.
- YAML configurations.

## Phase 3 — HEIR integration

Deliverables:

- Reproducible HEIR installation.
- Working HEIR-generated computation.
- Native compilation pipeline.
- Direct OpenFHE comparison.
- Compiler overhead measurement.
- Optimization pass investigation.
- Artifact caching.
- Compiler version tracking.

## Phase 4 — Developer product

Deliverables:

- Polished CLI.
- Installation instructions.
- Cross-platform testing.
- Documentation.
- Example models.
- HTML reports.
- GitHub CI.
- Regression testing.
- First public release.

## Phase 5 — Research and commercialization

Deliverables:

- Public benchmark dataset.
- Technical research blog.
- Cross-hardware experiments.
- Open-source community feedback.
- Customer interviews.
- Design partners.
- Paid pilot exploration.

---

# 27. FIRST 30-DAY TARGET

Week 1:
Research, environment setup, OpenFHE and encrypted dot product.

Week 2:
CLI, benchmark runner, linear regression and correctness tests.

Week 3:
HEIR integration and direct backend comparison.

Week 4:
Documentation, reproducibility, reports and initial public release.

Treat this as an ambitious planning target.

Adjust the timeline based on actual compiler integration complexity.

Initial experimental targets:

- 10,000 numerical records.
- 32–50 features.
- Successful encrypted evaluation.
- Measured accuracy against plaintext.
- Reproducible benchmark reports.
- Measured memory usage.
- Measured execution cost.
- At least two genuine execution pathways.

Do not sacrifice correctness to meet artificial deadlines.

---

# 28. RESEARCH PUBLICATION OPPORTUNITY

Investigate whether the project could produce a credible
research paper.

Potential research title:

"Pico: A Reproducible Framework for Cross-Backend
Performance Evaluation of Homomorphically Encrypted
Machine Learning Inference"

Potential contributions:

- Unified encrypted ML benchmark methodology.
- Cross-backend performance comparison.
- Compiler-generated versus manually implemented execution.
- Cost-aware encrypted computation analysis.
- Cross-hardware performance characterization.
- Automated configuration recommendation.
- Reproducible benchmark datasets.

Determine which contributions are genuinely novel after
reviewing related work.

Do not claim novelty before conducting a literature review.

---

# 29. ENGINEERING RULES

Follow these rules throughout development:

1. Write production-quality code.
2. Keep the initial architecture simple.
3. Prefer working vertical slices.
4. Avoid speculative abstractions.
5. Do not implement custom cryptography.
6. Pin important dependencies.
7. Record exact compiler and library versions.
8. Add meaningful automated tests.
9. Verify every implementation through execution where possible.
10. Never fabricate successful test results.
11. Never substitute simulated encryption for actual FHE.
12. Clearly identify mock implementations.
13. Preserve raw benchmark measurements.
14. Document hardware and software environments.
15. Use independent plaintext references.
16. Keep benchmark code reproducible.
17. Maintain a changelog.
18. Record architectural decisions.
19. Keep documentation synchronized with implementation.
20. Explain technical tradeoffs.
21. Keep sensitive data out of logs and version control.
22. Do not introduce paid infrastructure without justification.
23. Avoid unnecessary external dependencies.
24. Do not claim production readiness prematurely.
25. Do not publish repositories, deploy paid services or send
    external communications without authorization.

Maintain the following project documents as the project evolves:

- README.md
- ROADMAP.md
- ARCHITECTURE.md
- METHODOLOGY.md
- THREAT_MODEL.md
- RESEARCH.md
- EXPERIMENTS.md
- DECISIONS.md
- CHANGELOG.md

---

# 30. SUCCESS CRITERIA

The first version is successful when a developer can:

1. Install Pico.
2. Verify their local environment.
3. Generate a synthetic dataset.
4. Execute a plaintext model.
5. Execute the equivalent model with real homomorphic encryption.
6. Decrypt and validate the result.
7. Understand the performance overhead.
8. Understand the numerical accuracy tradeoff.
9. Export a reproducible benchmark report.
10. Compare different execution configurations.

The product must provide value even before we launch any
commercial cloud platform.

The long-term success criteria are:

- Developers using the CLI independently.
- Researchers reproducing published results.
- External contributors adding backends.
- Organizations using performance data for technical decisions.
- Customers willing to pay for managed benchmarking and
  optimization capabilities.

---

# 31. HOW WE WILL WORK TOGETHER

Act as a hands-on technical co-founder.

Whenever we work on a feature:

1. Understand the objective.
2. Inspect existing code and research.
3. Verify relevant dependencies and documentation.
4. Explain the proposed approach.
5. Identify risks and tradeoffs.
6. Implement the smallest complete solution.
7. Execute tests.
8. Validate results.
9. Update documentation.
10. Record findings and remaining limitations.

If you have access to a development environment, use it to
perform the work rather than simply giving me instructions.

If something cannot be executed, clearly explain the blocker.

Do not repeatedly ask for confirmation on routine engineering
decisions.

Keep implementation modular, measurable and reproducible.

---

# 32. FIRST TASK — START HERE

Start with Phase 0.

Perform deep technical research before finalizing the
implementation.

I want you to:

1. Inspect the Google HEIR GitHub repository in depth.
2. Understand its architecture and compilation pipeline.
3. Inspect its encrypted matrix-vector multiplication examples.
4. Inspect OpenFHE's examples and APIs.
5. Research all existing FHE benchmarking frameworks.
6. Identify the actual gap in the existing ecosystem.
7. Compare HEIR, OpenFHE, Concrete ML and other relevant tools.
8. Determine the simplest technically credible MVP.
9. Evaluate compatibility with Apple Silicon and Linux.
10. Design a practical installation and build strategy.
11. Define the first five reproducible experiments.
12. Finalize the repository architecture.
13. Define measurable acceptance criteria.
14. Identify technical and commercial risks.
15. Give an honest recommendation on whether this project
    deserves further investment.

After completing the research, proceed toward the first
working implementation:

A real encrypted dot-product benchmark using OpenFHE with
a plaintext reference, correctness validation, latency
measurement and structured JSON output.

Do not start by building a landing page, authentication system,
dashboard or commercial infrastructure.

Our first milestone is a scientifically credible,
working encrypted computation benchmark.

Let's build this as a real open-source deep-tech project
with the potential to become a venture-scale infrastructure
company.
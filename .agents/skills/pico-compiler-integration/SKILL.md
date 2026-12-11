---
name: pico-compiler-integration
description: Use for ONNX model ingestion, HEIR/MLIR compilation, OpenFHE/Lattigo adapters, execution and parameter search.
---

# Pico Compiler Integration

Read gate scope, playbook §3–6, and upstream pinned interfaces. Reuse ONNX/ORT, HEIR, OpenFHE Python/numpy/native, and existing harness. Static allowlisted operations, reject unsupported shapes/custom ops/external data; resource sandbox. Design thin adapter with explicit workload and parameter contract. Execute real HEIR-generated artifact and compare tuned same-backend manual reference; record compiler/build timing separately. Do not claim two OpenFHE pathways are independent backends. Use exhaustive small-grid policy filtering before Optuna; compare CryptOracle instead of recreating primitive modeling. Reject security/accuracy failures before ranking. Only implement once respective G1–G3 gate unlocked.

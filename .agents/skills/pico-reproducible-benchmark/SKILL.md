---
name: pico-reproducible-benchmark
description: Use for benchmark design, measurement, fixture construction, correctness, comparisons, or interpreting Pico performance results.
---

# Pico Reproducible Benchmark

Read playbook §5 and historical experiment README. Before running, specify test ID, exact fixture hash, workload/shape, independent plaintext baseline, equivalent security, output error/quality, packing/hardware/threads and run order. Seed synthetic fixtures only, not crypto randomness. Measure all outputs, cold setup and warm phases separately, bytes and independent RSS where possible, multiple fresh sessions, raw timings and uncertainty. Use upstream FHE benchmark interfaces and preserve unmodified reference. Do not infer p99 from 30 samples, compare wrappers as independent backends, or claim simulation as actual FHE. Save raw evidence and manifest via docs/templates/experiment.md; include skips and failures. No new benchmark expansion before G0 passes.

"""Real OpenFHE CKKS public-weight dot product; local research experiment."""
import argparse
import importlib.metadata
import json
import math
import os
import platform
import random
import resource
import statistics
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")


def timed(function):
    start = time.perf_counter_ns()
    result = function()
    return result, (time.perf_counter_ns() - start) / 1e6


def run(features=32, repetitions=30, warmup=3, seed=42):
    if not 2 <= features <= 1024 or repetitions < 1 or warmup < 0:
        raise ValueError("features must be 2–1024, repetitions positive, warmup nonnegative")
    import openfhe as fhe

    slots = 1 << (features - 1).bit_length()
    rng = random.Random(seed)
    weights = [rng.uniform(-1, 1) for _ in range(features)]
    params = fhe.CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(1)
    params.SetScalingModSize(40)
    params.SetBatchSize(slots)
    params.SetSecurityLevel(fhe.HEStd_128_classic)

    def setup():
        cc = fhe.GenCryptoContext(params)
        for feature in (fhe.PKE, fhe.KEYSWITCH, fhe.LEVELEDSHE, fhe.ADVANCEDSHE):
            cc.Enable(feature)
        return cc

    cc, setup_ms = timed(setup)
    keys, key_ms = timed(cc.KeyGen)
    if not keys.good():
        raise RuntimeError("OpenFHE key generation failed")
    _, eval_key_ms = timed(lambda: cc.EvalSumKeyGen(keys.secretKey))
    w, weight_ms = timed(lambda: cc.MakeCKKSPackedPlaintext(weights + [0.] * (slots - features)))
    samples = []
    for i in range(warmup + repetitions):
        x = [rng.uniform(-1, 1) for _ in range(features)]
        ref, plain_ms = timed(lambda: math.fsum(a*b for a,b in zip(x, weights)))
        start = time.perf_counter_ns()
        pt, encod_ms = timed(lambda: cc.MakeCKKSPackedPlaintext(x + [0.] * (slots - features)))
        ct, encrypt_ms = timed(lambda: cc.Encrypt(keys.publicKey, pt))
        output, eval_ms = timed(lambda: cc.EvalSum(cc.EvalMult(ct, w), slots))
        decrypted, decrypt_ms = timed(lambda: cc.Decrypt(keys.secretKey, output))

        def decode():
            decrypted.SetLength(1)
            return decrypted.GetRealPackedValue()[0]

        actual, decode_ms = timed(decode)
        end_ms = (time.perf_counter_ns() - start) / 1e6
        if not math.isfinite(actual):
            raise RuntimeError("nonfinite decrypted result")
        error = abs(actual - ref)
        passed = error <= 1e-5 + 1e-5 * abs(ref)
        if i >= warmup:
            samples.append(dict(plaintext_ms=plain_ms, encoding_ms=encod_ms, encryption_ms=encrypt_ms,
                                evaluation_ms=eval_ms, decryption_and_library_decode_ms=decrypt_ms,
                                extraction_ms=decode_ms, local_end_to_end_ms=end_ms,
                                absolute_error=error, passed=passed,
                                reference=ref, decrypted=actual))
        elif not passed:
            raise RuntimeError("warmup correctness failed")

    fields = [k for k in samples[0] if k.endswith("_ms")]
    summary = {k: dict(median=statistics.median([s[k] for s in samples]),
                       mean=statistics.mean([s[k] for s in samples]),
                       stdev=statistics.stdev([s[k] for s in samples]) if repetitions > 1 else None)
               for k in fields}
    input_bytes = len(fhe.Serialize(ct, fhe.BINARY))
    output_bytes = len(fhe.Serialize(output, fhe.BINARY))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        "schema_version": "0.1",
        "status": "pass" if all(s["passed"] for s in samples) else "fail",
        "environment": {"os": platform.platform(), "architecture": platform.machine(),
                        "python": sys.version.split()[0], "openfhe_package": importlib.metadata.version("openfhe"),
                        "omp_num_threads_requested": os.environ["OMP_NUM_THREADS"]},
        "workload": {"name": "dot_product", "features": features, "seed": seed, "weights": "public",
                     "distribution": "uniform[-1,1]", "repetitions": repetitions, "warmups": warmup,
                     "records_per_ciphertext": 1},
        "encryption": {"scheme": "CKKS", "security_target_bits": 128,
                       "security_validation": "OpenFHE HEStd_128_classic automatic ring selection; not independently audited",
                       "ring_dimension": cc.GetRingDimension(), "slots_used_for_reduction": slots,
                       "configured_multiplicative_depth": 1, "scaling_mod_size_bits": 40,
                       "output_ciphertext_level": output.GetLevel(), "bootstrapping": False},
        "setup_ms": {"context": setup_ms, "key_generation": key_ms, "evaluation_key_generation": eval_key_ms,
                     "public_weight_encoding": weight_ms},
        "timing_ms": summary, "samples": samples,
        "accuracy": {"mae": statistics.mean(s["absolute_error"] for s in samples),
                     "rmse": math.sqrt(statistics.mean(s["absolute_error"]**2 for s in samples)),
                     "max_absolute_error": max(s["absolute_error"] for s in samples),
                     "absolute_tolerance": 1e-5, "relative_tolerance": 1e-5},
        "memory": {"input_ciphertext_bytes": input_bytes, "output_ciphertext_bytes": output_bytes,
                   "peak_process_rss_bytes": rss if sys.platform == "darwin" else rss * 1024},
        "limitations": ["Local execution only; weights public; output confidentiality only until client decrypts.",
                        "No transport or serialization latency in the end-to-end timer.",
                        "Plaintext Python baseline is a correctness reference, not a tuned performance baseline.",
                        "Process-wide RSS includes Python, libraries and serialization.",
                        "Single process/session; cryptographic randomness intentionally not seeded."]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--features", type=int, default=32)
    parser.add_argument("--repetitions", type=int, default=30)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        report = run(**vars(args))
    except Exception as exc:
        print(json.dumps({"schema_version":"0.1","status":"error","error":str(exc)}))
        return 2
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

# Pico — milestone zero

A local scientific prototype, not a finished product or secure distributed deployment. Both programs call real OpenFHE CKKS, use public weights, encrypt the input, evaluate ciphertext operations, decrypt, and compare against a plaintext reference.

## Quick experiment: Python binding (tested Debian 13 x86_64, Python 3.12)
```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
OMP_NUM_THREADS=1 python benchmark.py --features 32 --repetitions 30
python -m unittest -v
```
The pinned wheel is built for Ubuntu 24.04; for other OS/Python combinations use the official OpenFHE Python build instructions or the native route. Do not assume this wheel works on macOS.

## Native C++ worker (actually built and executed)
OpenFHE commit b59e1f291965f14fbee5172cd83a20f5b856204f (1.6.1). Use CMake, Ninja, GCC/Clang and a local installation prefix. On macOS use native arm64 tools; platform smoke testing is still required.
```sh
git clone https://github.com/openfheorg/openfhe-development.git openfhe-src
git -C openfhe-src checkout b59e1f291965f14fbee5172cd83a20f5b856204f
git -C openfhe-src submodule update --init --recursive
cmake -S openfhe-src -B openfhe-build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$PWD/openfhe-install" -DBUILD_UNITTESTS=OFF \
  -DBUILD_EXAMPLES=OFF -DBUILD_BENCHMARKS=OFF -DGIT_SUBMOD_AUTO=OFF \
  -DWITH_OPENMP=OFF -DWITH_NUMA_INTERLEAVE=OFF -DWITH_NATIVEOPT=OFF
cmake --build openfhe-build -j 4
cmake --install openfhe-build
cmake -S native -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$PWD/openfhe-install"
cmake --build build
./build/pico-dot 32 30 > results/native-local.json
```
The native worker uses a different deterministic RNG than the Python experiment. The results are not a controlled cross-path performance comparison. Native JSON deliberately does not yet report RSS or serialized sizes; Python does. Both reuse a session key, use fresh encryptions and exclude transport; no cryptographic randomness is seeded. The native worker reports errors to stderr, not JSON, on exceptions.

## Files
- benchmark.py — CLI / actual OpenFHE binding experiment
- native/dot.cpp — independent native reference implementation
- test_benchmark.py — validation of invalid input and real non-power-of-two CKKS inference
- results/ — raw measured results and environment, not examples or simulations
- ../../docs/research/phase-0.md — Phase 0 findings and decisions

Security: OpenFHE's HEStd_128_classic selection is requested without forcing a smaller ring. This is not an independent parameter audit. No secret keys are written. Model weights are public; FHE does not prove correct evaluation or prevent output-based model extraction. This prototype only uses synthetic data and is not production-ready.

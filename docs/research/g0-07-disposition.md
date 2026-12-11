# G0-07 · Working-name decision and dependency disposition

> Historical review. [ADR 0005](../decisions/0005-us-first-experiment.md) selects the US. See the [current closure record](g0-07-us-closure.md).

2026-12-11 · Codex desk review · [Founder direction](../decisions/0004-working-name-and-dependencies.md) · [Previous evidence](g0-rights.md) · [Source register](g0-source-register.json)

**Recommendation: HOLD the encrypted study.** The package and working-name questions have practical resolutions. A location-specific right to perform the essential CKKS work remains undetermined. Excluding an optional wheel is feasible. Excluding CKKS while promising the same CKKS study is not. Keep G0-07 blocked and G0-09 pending.

| Acceptance check | Finding | Disposition |
|---|---|---|
| Versions and rights recorded | The register lists 16 repositories, full source commits, roles, dispositions and Git blob identities for license evidence. Component exceptions and unbuilt artifacts are discussed below. | Source plan recorded. No binary or host closure claimed. |
| Unresolved IP excluded | The wheel, unreviewed downloads, real datasets, external models and distribution are excluded. A potential patent issue concerns the required computation itself. | No CKKS execution until the use and location are reviewed. |
| Name checked | Public uses were identified. The founder selected a working name only. | Satisfied for internal research. No commercial mark clearance. |

## The smallest viable dependency plan

The proposed reference target is a local Linux x86-64 CPython 3.12 environment, privately built for synthetic research. This is a proposed software target, not a statement of physical location or an available machine. The current desktop reports Darwin arm64, macOS 27.2, Apple clang 21.0.0 and Python 3.14.7. CMake and Ninja were absent from PATH. Do not use a Linux binary there or claim Apple Silicon compatibility. No installation or build was attempted.

1. **Replace the prebuilt OpenFHE wheel.** The [wheel inspection](g0-rights.md#exact-native-source-and-python-artifact) found a CPython-specific extension and bundled libgomp. Keep the old requirements file as historical evidence. Exclude this wheel from the proposed run. The concern is missing runtime provenance, not a general prohibition on GPL software. [GCC’s runtime exception](https://github.com/gcc-mirror/gcc/blob/04696df09633baf97cdbbdd6e9929b9d472161d3/COPYING.RUNTIME) applies on defined terms to eligible compilation. It does not identify an unknown binary.
2. **Use one native core.** The [OpenFHE build definition](https://github.com/openfheorg/openfhe-development/blob/b59e1f291965f14fbee5172cd83a20f5b856204f/CMakeLists.txt) allows OpenMP, automatic submodule updates, NTL, tcmalloc, NUMA interleaving, native optimization, tests, examples and benchmarks to be disabled. Require those options off, a shared build, and only the pinned cereal headers. Do not pull additional source implicitly. The archived configuration shows precedent for several options, not proof of the proposed build.
3. **Build the binding directly.** The [v1.6.1.0 binding](https://github.com/openfheorg/openfhe-python/blob/a016560c6a03e13f09ba59e07cb131597202039a/CMakeLists.txt) discovers OpenFHE, Python development files and pybind11 ≥2.12 and can link shared OpenFHE libraries. Use the register’s CPython, pybind11, CMake, Ninja and GCC revisions. Bind both interfaces to the same private install prefix. The version request alone does not enforce identical binaries. Avoid packaging scripts that copy runtimes.
4. **Inspect before loading.** After authorization, capture compiler, sysroot, package sources and checksums. Use static ELF inspection of the executable, Python extension, baseline and every dependency. Resolve needed libraries and search paths relative to the actual host. Reject unexpected libgomp, libomp, second OpenFHE installations, system fallbacks, unreviewed downloads or unresolved links. Match OpenFHE library SHA-256 values across both paths. Reconcile C/C++ runtimes, loader, libc, math and numerical libraries with installed package versions, licenses and notices. Static inspection does not cover all dynamic loads. Confirm actual loaded paths in the isolated approved run before accepting results.
5. **Keep separate obligations separate.** The [estimator](https://github.com/malb/lattice-estimator/blob/67e4e7d7f658b572128c22698a0fb6226e1e8358/README.rst) is a separate assessment tool. No bundled Sage distribution. Record the assessor’s exact Sage environment and evidence before relying on it. The [synthetic comparison](g0-protocol.md#public-harness-review) remains subject to custody and resource checks. The disabled-security toy, remote mode, MNIST, external weights and unpinned build downloads are excluded. These exclusions do not mark G1-06 or G1-08 complete.

## Numerical baseline and artifact evidence

The [NumPy 2.2.6 release](https://pypi.org/project/numpy/2.2.6/) has platform-specific files. For the proposed Linux CPython 3.12 target, read the [release JSON](https://pypi.org/pypi/numpy/2.2.6/json), selected the exact manylinux x86-64 filename in the register, compared the wheel SHA-256 against metadata, and read the ZIP directory and dist-info license in memory without importing it. The digest matched. This checks byte identity against the publisher's metadata, not independent build provenance.

| Bundled component | Terms reported in this wheel |
|---|---|
| OpenBLAS and LAPACK in libscipy_openblas64_ | BSD-3-Clause and BSD-3-Clause-Attribution. Keep both notices. |
| libgfortran | GPL-3.0 with GCC exception per the archive. Retain the exact runtime and exception texts. |
| libquadmath | LGPL-2.1-or-later. Do not repackage or distribute this runtime under Pico terms. |
| lapack-lite, dragon4, libdivide | BSD-3-Clause, MIT and Zlib respectively. Retain embedded terms. |

The archive also lists Meson, spin and tempita as build-related components. Preserve its complete notice set, including the separate random module notices. Do not infer individual runtime source versions from their sonames. The archive hash fixes the reviewed bundle. Recheck host linkage and exclude unreviewed replacements. The proposed use is an unchanged local tool. A different platform, source rebuild or redistribution requires new evidence. Do not silently switch to a slower [no-BLAS build](https://numpy.org/doc/2.2/building/blas_lapack.html) as a speed baseline.

For the source register, resolve tags to full commits, read the listed files at those commits and compare their Git blob IDs. A matching blob establishes which text was reviewed, not the integrity of a compiled library. Root notices do not cover every included file. Tools and reference-only entries are not application dependencies. No source archive, binary or third-party code was added to Git.

**Build-tool metadata limits.** The [pybind11 index](https://pypi.org/pypi/pybind11/2.13.6/json) and [CMake index](https://pypi.org/pypi/cmake/3.31.6/json) returned publisher digests only. Their wheels were neither inspected nor selected. The exact Ninja 1.12.1 PyPI lookup returned HTTP 404. Use the [upstream Ninja source revision](https://github.com/ninja-build/ninja/tree/2daa09ba270b0a43e1929d29b073348aa985dfaa) in the register rather than assuming an identically numbered Python package. Only the two archive entries reflect byte comparisons. No complete distribution SBOM is claimed.

## Notices beneath the root license

OpenFHE installs the cereal include tree. The pinned [cereal license](https://github.com/openfheorg/cereal/blob/984e3f194862b17916536b5fade40cba6e47a6fe/LICENSE) covers its own BSD-3-Clause code. Retain the following additional notices even when no headers are redistributed.

| Pinned component | Source finding and treatment |
|---|---|
| [RapidJSON](https://github.com/openfheorg/cereal/blob/984e3f194862b17916536b5fade40cba6e47a6fe/include/cereal/external/rapidjson/rapidjson.h) | MIT header. Preserve copyright, permission and warranty text. Check any embedded compatibility headers separately. |
| [RapidXML 1.13](https://github.com/openfheorg/cereal/blob/984e3f194862b17916536b5fade40cba6e47a6fe/include/cereal/external/rapidxml/license.txt) | Dual Boost 1.0 or MIT. Record MIT as the proposed choice and retain the accompanying file. |
| [Base64 header](https://github.com/openfheorg/cereal/blob/984e3f194862b17916536b5fade40cba6e47a6fe/include/cereal/external/base64.hpp) | zlib-style terms. Preserve origin, mark altered sources and retain the notice. |

Retain BSD notices, conditions and disclaimers, and respect non-endorsement clauses. For Apache components check attribution, modifications and any NOTICE file. The [Apache patent grant](https://www.apache.org/licenses/LICENSE-2.0#patent) is tied to contributors and the covered work. It cannot be transferred to a different implementation by choosing an Apache tool. No Pico license is selected. No code, wheels, images or copied model files are authorized for distribution.

## Patent screen and next decision

See the [India–US comparison](g0-07-india-us.md) for the updated claim screen. It gives higher priority to scaling and decryption claims than to the original US11115182B2 lead. India is the recommended first jurisdiction to review. Neither country is cleared or selected.

[OpenFHE’s license](https://github.com/openfheorg/openfhe-development/blob/b59e1f291965f14fbee5172cd83a20f5b856204f/LICENSE) permits use under BSD-2-Clause and contains no express patent grant. The [project discussion](https://openfhe.discourse.group/t/question-about-the-openfhe-patents-and-usage/68) explicitly disclaims patent assurances. [CryptoLab](https://www.cryptolab.co.kr/en/home/) asserts rights related to CKKS. [US11115182B2](https://patents.google.com/patent/US11115182B2/en) concerns approximate encrypted-message processing. This is a search lead, not evidence that any particular claim covers Pico, that a license is required, or that it is the only relevant family.

[WIPO explains territorial scope](https://www.wipo.int/en/web/patents/faq_patents). Neither a US record nor the absence of a hit in another country decides this question. No blanket research exemption, noncommercial safe harbor or worldwide permission was established. No infringement finding was made.

**Next decision.** Identify where the computation would physically run. For that location, review the proposed private, zero-spend synthetic study against current official family records, live claims, any applicable permission or exception, and qualified advice where uncertain. Record the territory, reviewed operations (encoding, encryption, public multiplication, slot reduction, decryption), source versions, decision basis, reviewer, date and limits. No contact with a rights holder is authorized. Keep sensitive advice outside this repository. Reopen for another location or external use.

Until then, continue only desk review and repository checks. If the review supports the use and all included components have traceable rights, reassess G0-07 and take the proposed budget to founder review. If rights cannot be established within constraints, recommend NO-GO for this proposal. Do not quietly switch schemes or treat a plaintext simulation as G1 evidence.

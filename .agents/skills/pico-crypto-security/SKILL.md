---
name: pico-crypto-security
description: Use for FHE parameters, post-quantum cryptography, security claims, key management, threat models, or security review.
---

# Pico Crypto Security

Read SECURITY.md and playbook §4 and sources. Separate computation, transport, signing, storage and key custody. For FHE record N, full applicable modulus chain, distributions, scale, slots/depth, estimator version and threat model; never assume enum equals audit. Existing classic-only smoke is not PQ evidence. During G1 compare actual quantum-targeted profile under same fixture and cost/accuracy policy, require independent assessment. Reject invalid/security-disabled configs. Keep client secrets and decrypted data out of server/logs; address CKKS decrypt sharing, malleability, metadata and model extraction. No unsupported FIPS/CNSA/quantum-proof claims. Use upstream cryptography, verified protocol negotiation, versioning and migration; TEE/MPC trust assumptions distinct. Stop sensitive data use until qualified independent review.

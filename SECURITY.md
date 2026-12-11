# Security policy — research stage

Pico is not audited or production-ready. Do not use it with sensitive data or deploy it as a security boundary. Report suspected vulnerabilities privately to the repository owner using GitHub private vulnerability reporting if enabled; otherwise ask for a secure reporting channel. Do not publish keys, exploit details or customer information in issues.

Threat model initially: honest-but-curious evaluator, public model weights, secret inputs and customer-held decryption key. FHE does not establish malicious evaluation integrity, output privacy after decryption, or eliminate metadata/model extraction risk. Review CKKS decryption-output sharing and key recovery concerns (https://openfhe.org/security-of-ckks/). Keep all experiments synthetic until independent review and approval.

Quantum readiness:
- Track NSA/NIST advisories and HE security guidance (see founder playbook §4 and §8).
- Original smoke requests HEStd_128_classic. G1 must test HEStd_128_quantum, independently assess actual parameters and quantify impact. Record N, modulus chain, distributions, slots, depth and estimation model/version; fail closed.
- ML-KEM key establishment and ML-DSA/SLH-DSA signatures are separate from homomorphic computation. Use existing reviewed implementations; hybrid TLS negotiation alone does not provide quantum authentication. No CNSA or FIPS claims.
- Version algorithms/keys/parameters and maintain migration/rotation/revocation policies; a compromised scheme must be quarantined. Re-encrypt where possible; prior captured ciphertext is not retroactively protected. TEE/MPC alternatives require explicit trust policy and consent.
- Restrict untrusted model parsing to static allowlisted ops with resource limits, no external files or executable custom ops. Keep credentials and decrypted results out of telemetry. Independent cryptographic and app security review required before production.

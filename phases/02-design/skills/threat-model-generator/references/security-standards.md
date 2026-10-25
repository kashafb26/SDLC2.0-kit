# Security Standards Map

Used by `threat-model-generator` and `security-review-generator`. Map every finding or threat to **OWASP** by default. Map to a compliance framework **only when the user names it** at intake (or a BRD constraint, SoW or environment intake names it); never add one because the data "sounds regulated". Suggest it as an open question instead.

Cite IDs exactly as published. If you are unsure of an exact control ID, cite the family (e.g. `ASVS V5`) rather than guessing a sub-requirement.

## OWASP (always)

| Standard | Use for | ID form |
|---|---|---|
| OWASP Top 10 (2021) | The headline category of a code or config finding | `A01:2021 Broken Access Control` … `A10:2021 SSRF` |
| OWASP API Security Top 10 (2023) | Findings on an HTTP API | `API1:2023 Broken Object Level Authorization` … |
| OWASP ASVS 4.0.3 (or 5.0 if the customer uses it; 5.0 renumbers the chapters, so always state the version) | The verification requirement a fix must meet; the level (L1/L2/L3) agreed at intake, default L1 for a demo or internal tool, L2 for most production work | Chapter `V2 Authentication`, `V3 Session`, `V4 Access Control`, `V5 Validation`, `V6 Cryptography`, `V7 Logging`, `V8 Data Protection`, `V9 Communications`, `V10 Malicious Code`, `V12 Files`, `V13 API`, `V14 Configuration`; requirement `V5.3.4` only when certain |
| OWASP Top 10 for LLM Applications (2025) | Findings on features that call an LLM | `LLM01:2025 Prompt Injection` … |
| CWE | The weakness, when it is clear | `CWE-89` |

Top 10 2021 categories: A01 Broken Access Control · A02 Cryptographic Failures · A03 Injection · A04 Insecure Design · A05 Security Misconfiguration · A06 Vulnerable and Outdated Components · A07 Identification and Authentication Failures · A08 Software and Data Integrity Failures · A09 Security Logging and Monitoring Failures · A10 Server-Side Request Forgery.

## Threat categories (STRIDE)

| Letter | Threat | Property violated | Typical mitigation family |
|---|---|---|---|
| S | Spoofing | Authentication | ASVS V2, V3 |
| T | Tampering | Integrity | ASVS V5, V6, V10 |
| R | Repudiation | Non-repudiation | ASVS V7 |
| I | Information disclosure | Confidentiality | ASVS V6, V8, V9 |
| D | Denial of service | Availability | Rate limits, quotas, timeouts (ASVS V11, V13) |
| E | Elevation of privilege | Authorisation | ASVS V4 |

## Compliance frameworks (only when named)

Map at the level of the control area, and say that a mapping is not an audit or a certification.

| Framework | Map to | Notes |
|---|---|---|
| SOC 2 | Trust Services Criteria, e.g. `CC6.1` logical access, `CC6.6` boundary protection, `CC6.7` data in transit, `CC7.2` monitoring, `CC8.1` change management | |
| ISO/IEC 27001:2022 | Annex A controls, e.g. `A.5.15` access control, `A.8.5` secure authentication, `A.8.9` configuration management, `A.8.12` data leakage prevention, `A.8.16` monitoring, `A.8.24` cryptography, `A.8.28` secure coding | |
| GDPR (and UK GDPR) | Articles, e.g. `Art. 5(1)(f)` integrity and confidentiality, `Art. 25` data protection by design, `Art. 32` security of processing, `Art. 33` breach notification, `Art. 9` special-category data (health, biometrics) | A DPIA (`Art. 35`) is an open question for the owner, not something to write |
| HIPAA | Security Rule safeguards, e.g. `164.312(a)` access control, `164.312(b)` audit controls, `164.312(e)` transmission security | US only; ask before assuming it applies |
| PCI DSS v4.0 | Requirements, e.g. `Req 3` protect stored account data, `Req 4` encrypt transmission, `Req 6` secure software, `Req 8` authentication | Only when card data is stored, processed or transmitted; a hosted payment page usually takes the system out of most scope, so say so |

## Severity

Use one scale in both skills, so a threat and a finding about the same weakness rank the same.

| Severity | Meaning |
|---|---|
| Critical | Exploitable now, remotely, without special access, with serious impact: exposed live secret, unauthenticated data access, remote code execution, public bucket holding personal data |
| High | Exploitable with modest effort or access, or serious impact behind one control: injection behind login, missing authorisation check on an object, admin port open to the internet |
| Medium | Needs several conditions, or limited impact: missing rate limit, verbose errors, weak but not broken crypto settings, outdated dependency with no known reachable exploit |
| Low | Hardening and hygiene: missing security headers, long log retention of non-sensitive data |

Severity reflects the evidence. When exploitability can't be judged from the code (for example a vulnerable dependency whose vulnerable function may not be called), say so and rate on what is known.

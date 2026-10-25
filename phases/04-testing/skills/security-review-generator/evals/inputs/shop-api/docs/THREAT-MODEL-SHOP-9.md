# Threat Model: Shopco order API (excerpt)

| Field | Value |
|---|---|
| Document ID / version | THREAT-MODEL-SHOP-9 · 1.0 Approved |
| Standards | OWASP Top 10 2021 · ASVS 4.0 L2 |

## Threat Register (excerpt)

| ID | Element | STRIDE | Threat | Severity | Mitigation | Status |
|---|---|---|---|---|---|---|
| TM-01 | API `/orders/:id` | I | A signed-in customer reads another customer's order by changing the ID | High | SEC-01 | Needs mitigation |
| TM-02 | API auth | S | A forged or unsigned token is accepted | Critical | SEC-02 | Needs mitigation |
| TM-03 | Repository / pipeline | I | Payment provider secret leaks from code or CI | Critical | SEC-03 | Needs mitigation |
| TM-04 | Invoices bucket | I | Invoices (names, addresses) readable by anyone with the URL pattern | High | SEC-04 | Needs mitigation |
| TM-05 | `/login` | S | Credential stuffing against login | Medium | SEC-05 | Needs mitigation |

## Mitigations

| ID | Mitigation | Threats |
|---|---|---|
| SEC-01 | Every order read checks the order belongs to the caller (or caller is admin) | TM-01 |
| SEC-02 | Tokens verified with the secret and a pinned algorithm; expiry ≤ 1 day | TM-02 |
| SEC-03 | Secrets only from the secret store; secrets scan in CI | TM-03 |
| SEC-04 | Bucket private; invoices served through short-lived pre-signed URLs | TM-04 |
| SEC-05 | Rate limit and lockout on `/login` | TM-05 |

## Security NFRs (from BRD-SHOP-9)

| ID | Requirement |
|---|---|
| NFR-04 | No secrets in source control. |
| NFR-05 | Customer personal data encrypted at rest and in transit. |

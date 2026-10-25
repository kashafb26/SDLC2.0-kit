# API Design Template

````markdown
# API Design: <API name>

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | API-<ref> |
| API version | v1 (initial) / vN |
| Status / date | Draft — pending review · <YYYY-MM-DD> |
| Detail level | brief / standard / full |
| Traces to | SDD-<ref> vX §7.4 · BRD-<ref> vX (Domain Model, NFRs) · EST-<ref> (INF-) |
| Spec | `docs/api/openapi/<api-name>.yaml` (OpenAPI 3.1) — validated with <tool / parse only> |
| Conventions | api-conventions (deviations in §13) |

Change log — add from the second version: `| Version | Date | Change |`.
Approvals — one row per approver (API owner, security, consumers' representative; once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Consumers and Audience
| Consumer | Type (internal / partner / public / browser) | Operations exposed | Auth |
|---|---|---|---|

## 3. Resource Model and Naming
Resources (from the Domain Model, exact names), URL structure, ID formats, time and money formats, and state enums.

## 4. Operations
| SDD ID | Method + path | operationId | Purpose | Auth / scopes | Idempotent? | Errors (codes) |
|---|---|---|---|---|---|---|
| API-01 | POST /bookings | createBooking | … | `bookings:write` | Idempotency-Key | DATES_UNAVAILABLE, VALIDATION_FAILED |

SDD interfaces **not** exposed to this audience, and why.

## 5. Authentication, Authorisation and Key Rotation
- Method per audience; scopes, and the operation-to-scope mapping
- Credential issuance and storage (consumer side and server side)
- **Rotation:** two active keys or secrets; the rotation steps; the overlap window (TBD / from source); revocation; audit logging
- Webhook signing secrets: rotation as above

## 6. Rate Limits and Quotas
| ID | Tier / consumer | Limit | Burst | Quota | Source |
|---|---|---|---|---|---|
| RL-01 | Partner (default) | TBD (Q-xx) | TBD | TBD | — |
Headers: `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`. Behaviour on 429.

## 7. Versioning and Deprecation
Scheme (URL / header), what counts as breaking, the deprecation notice (TBD / source), `Deprecation` and `Sunset` headers, how consumers are told, and compatibility with existing consumers.

## 8. Error Model
Problem Details (RFC 9457) with `code`. Catalogue:
| Code | HTTP status | When | Source (RULE / TR / SDD error) | Retryable? |
|---|---|---|---|---|

## 9. Idempotency, Pagination, Filtering
Operations requiring `Idempotency-Key`; the stored-result window (TBD / source); conflicts on key reuse. Cursor pagination parameters and maximums (source / TBD). Filters and sorts per list.

## 10. Webhooks and Events
| ID | Event | Trigger (TR- / FLOW-) | Payload (key fields) | Delivery (at-least-once, retries) | Signing |
|---|---|---|---|---|---|

Subscription management and secret rotation.

## 11. Security and Privacy
Input validation, CORS (browser consumers only), personal data in responses (minimised), logging and audit, abuse protection.

## 12. Gateway Integration Notes
- **Vendor-neutral:** routing per environment, auth enforcement at the gateway vs the service, throttling and usage plans mapped to RL- tiers, API key management, request validation against the spec, CORS, logging and tracing (request IDs), WAF / IP allow-lists if required.
- **<Gateway product> specifics** (only if known): e.g. usage plans and API keys, stage variables, authorisers; plugins and consumers; products and policies.

## 13. Deviations from Conventions
Each deviation, and why.

## 14. Design-Change Questions for the SDD
Issues found while publishing that need an SDD decision.

## 15. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 16. Open Questions
| ID | Question | Ask (role) | Blocks |
|---|---|---|---|
````

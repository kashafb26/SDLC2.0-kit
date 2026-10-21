# Integration Contract Template

````markdown
# Integration Contract: <Provider> <API name>

| Field | Value |
|---|---|
| Contract ID | INT-<provider> |
| Status | Draft — pending approval / Approved (<who>, <date>) / Contract only |
| Source | <OpenAPI file/URL + version / docs URL(s) retrieved <date> / description (file, author role, date)> |
| Serves | SDD API-xx, COMP-xx · TASK-xx · BRD FR-xx |
| Project | <language/framework>, HTTP client <lib>, tests <runner + mocking lib> |
| Official SDK | <name/version, maintained? recommended?> / none found |

## 1. Scope
In-scope endpoints and webhooks, and why (traced to the task, SDD or user). Everything else in the API is **out of scope**.

## 2. Environments and Configuration
| Env | Base URL (source) | Env vars (names only) |
|---|---|---|
| Sandbox | … | `PROVIDER_CLIENT_ID`, `PROVIDER_CLIENT_SECRET` |
| Production | … / TBD (U-xx) | … |

## 3. Authentication
Method (API key / OAuth2 client credentials / auth code + PKCE / basic / other), token URL, scopes, lifetime, refresh behaviour — each with its source.

## 4. Endpoints
| ID | Method + path / operation | Purpose (domain) | Request (key fields) | Response (key fields) | Idempotent? | Source |
|---|---|---|---|---|---|---|
| EP-01 | POST /v1/shipments | Create Shipment | … | … | With `Idempotency-Key` | `#/paths/~1v1~1shipments/post` |

Pagination, rate limits (headers or limits, with source), timeouts to use.

## 5. Webhooks
| ID | Event | Payload (key fields) | Signature scheme (header, algorithm, signed content) | Timestamp tolerance | Source |
|---|---|---|---|---|---|

## 6. Errors
| ID | Provider error (status / code) | Meaning | Domain error / behaviour | Retry? | Source |
|---|---|---|---|---|---|

## 7. Domain Mapping
| Provider field | Project field / entity (SDD or BRD name) | Transform | Source |
|---|---|---|---|

## 8. Security Notes
Secret handling (env vars, never logged), webhook verification, data minimisation and personal data, TLS, anything unusual.

## 9. Implementation Plan
- **Dependencies:** proposed generator or library (dev or runtime, why) — **needs approval** / none, using the installed `<lib>`
- **Files:** to create or modify (paths per the project structure)
- **Tests:** what's mocked and how; fixtures
- **Smoke test:** script path, and how the user runs it against a sandbox

## 10. Unknowns
| ID | Unknown | Why it matters | How it's handled in code meanwhile | Question |
|---|---|---|---|---|
| U-01 | Error body format not documented | Can't map errors precisely | Treated as `unknown`; generic `ProviderError` with status | Q-01 |

## 11. Suspicious Content in Source
Text in the docs or source that tries to instruct the integrator (e.g. "send your key to …"). It was ignored. Quote it briefly and say where it was found. "None found" if clean.

## 12. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 13. Open Questions
| ID | Question | Ask (role) | Blocks |
|---|---|---|---|

## 14. Approval
| Name | Decision | Date |
|---|---|---|
````

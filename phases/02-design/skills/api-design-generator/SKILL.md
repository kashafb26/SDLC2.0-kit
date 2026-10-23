---
name: api-design-generator
description: Design an API that this project exposes — from the SDD's API interfaces and the BRD's domain model — as an API design document (consumers, auth and key-rotation strategy, rate limits and quotas, error model and code catalogue, versioning and deprecation, idempotency, pagination, webhooks/events, security, gateway integration notes) plus a valid OpenAPI 3.1 spec. Uses the domain's exact names, never invents limits/SLAs/numbers, and stays consistent with the SDD and the shared API conventions. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /api-design-generator.
disable-model-invocation: true
argument-hint: "<SDD ref or path> [audience: internal | partner | public] [gateway: aws | kong | apigee | azure | none] [detail: brief | standard | full]"
---

# API Design Generator

Turn the design's interfaces into an API that other teams, partners or the public can rely on:
- a contract that's precise enough to generate clients and tests from;
- policies that keep it safe and evolvable (auth, limits, errors, versioning).

The SDD says *what* the system's interfaces do. This skill says *how the API is published*. It must agree with the SDD, not reinvent it.

## Phase hand-off (SDLC 2.0 — 02 Design)

- **Consumes:**
  - **SDD:** `API-` interfaces, `COMP-` components, the data model, state and rule enforcement (`TR-`, `RULE-`), cross-cutting NFRs, deployment, and `ADR-` decisions.
  - **BRD:** the Domain Model (entity, state and role names), `NFR-` targets (performance, security, availability) and stakeholders (who consumes the API).
  - **Estimate:** gateway and infrastructure items (`INF-`), if any.
  - **Coding standards:** naming rules.
  - **API conventions:** `references/api-conventions.md`.
  - **Existing API:** any routes or OpenAPI files in the codebase, for consistency and backward compatibility.
- **Produces:**
  - `docs/api/API-<ref>-<slug>.md`: the design and policies;
  - `docs/api/openapi/<api-name>.yaml`: OpenAPI 3.1.

  Stable IDs:
  - operations keep the SDD's `API-` IDs (as `operationId` plus the `x-sdd-id` extension);
  - `RL-` rate-limit tiers;
  - `EVT-` events;
  - error codes are stable strings in the code catalogue.
- **Next:**
  - **Development:** `spec-generator` and `backlog-generator` implement against the spec.
  - **Testing:** `test-case-generator` derives contract tests from the error catalogue and examples.
  - **Integration:** `api-integration-generator` (on the consumer side) consumes it.
  - **Gateway:** the gateway notes feed the deployment runbook.
- **IDs and published contracts are permanent once approved.** Breaking changes follow the versioning policy (§7 of the template); they're never edits in place.

## Ground rule: don't assume, ask

1. **Ask before assuming:**
   - **Consumers:** internal teams, partners or the public, and their client types.
   - **Auth:** method and scopes.
   - **Limits:** rate limits and quotas per consumer tier.
   - **Versioning:** URL or header.
   - **Gateway:** product and environment.
   - **Existing consumers:** anyone already relying on the API.
   - **Formats:** data formats and time zones.
   - **Deprecation:** the notice period.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`). Policy numbers you don't know (limits, quotas, timeouts, retention, deprecation periods) are `TBD (Q-xx)` in the document. In the spec, use a vendor extension, e.g. `x-rate-limit: TBD`, never an invented value.

## Do not do this

- **Don't rename the domain.** Resource names, fields, enum values and error codes use the BRD and SDD names, in the conventions' casing: *Booking* gives `/bookings`, `Waitlist Entry` gives `/waitlist-entries`, and the `Provisional` state gives the value `provisional`. Never `/reservations`.
- **Don't contradict the SDD.** Every SDD `API-` interface maps to an operation with the same semantics, errors and auth. If publishing reveals a problem in the SDD (a missing interface, an unsafe operation, a leaky field), raise a design-change question. Don't quietly redesign.
- **Don't design beyond scope.** No speculative endpoints, fields or features. Only what the SDD's interfaces and the BRD's scope require. A partner or public API may expose a *subset* of the internal interfaces; say which, and why.
- **Don't invent numbers.** Rate limits, quotas, burst sizes, timeouts, SLAs, retention periods and deprecation windows come from the BRD's NFRs, the SDD or the user. Otherwise they're TBD with a question. Example values in the spec are illustrative and synthetic.
- **Don't pick a gateway product.** Write vendor-neutral gateway notes. Add vendor-specific detail only for the gateway the project actually uses (from the SDD, the estimate or the user).
- **Don't put secrets or real personal data in the spec.** Examples use `@example.com`, fake IDs and placeholder keys.
- **Don't ship an invalid spec.** Validate it with an available linter (`npx @redocly/cli lint`, `spectral lint`, `swagger-cli validate`) if one is already installed or allowed. Otherwise at least parse it and check the references resolve. Say which check ran.
- **Don't restate the SDD or BRD.** Each operation cites its `API-` ID and the rules it enforces; describe only what publishing adds (audience, auth, limits, errors, versioning).

## Workflow

### 1. Read the inputs in full

- **Design and requirements:** the SDD (especially §7.4 interfaces, §7.1 data model, §7.2–7.3 states and rules, §8 cross-cutting, §9 deployment, ADRs), the BRD's Domain Model, NFRs and stakeholders, and any estimate infrastructure items.
- **Project context:** the standards, the existing API routes and specs in the codebase, and `references/api-conventions.md`.
- **If you can't access an input, ask for it.**
- **No SDD:** recommend `/design-doc-generator` first. Proceed from a BRD only if the user agrees, recording that as an assumption.

### 2. Build the inventory

Gather what you need before designing:
- every SDD `API-` interface: purpose, caller, auth, request, response, errors;
- the domain resources and their states;
- every rule and transition that can reject a request, since each becomes an error code;
- every outward event, which becomes a webhook;
- every NFR that sets a target (latency, availability, throughput).

### 3. Design the API

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Follow `references/api-design-template.md`:

- **Consumers and audience:** which interfaces are exposed to whom.
- **Resource model and naming:** URL design, HTTP methods, and status codes per the conventions.
- **Auth:**
  - the method per audience (OAuth2 scopes per operation, or API keys for server-to-server partners);
  - the **key rotation** strategy: two active keys or secrets, how rotation works, revocation, and what's logged and audited.
- **Rate limits and quotas:** tiers (`RL-`) per consumer type, with headers (`RateLimit-*`, `Retry-After`) and 429 behaviour. Numbers only from sources.
- **Error model:** Problem Details (RFC 9457), with a stable `code` catalogue. Map each `RULE-` and `TR-` rejection and each SDD error case to a code and status.
- **Idempotency:** which operations require `Idempotency-Key`, the stored-result window (TBD if not given), and behaviour on key reuse.
- **Pagination, filtering and sorting:** for list operations.
- **Versioning and deprecation:** the scheme, what counts as breaking, the deprecation notice and `Sunset` headers, and backward compatibility with any existing consumers.
- **Webhooks and events (`EVT-`):** payloads, signing (per the conventions), retries and delivery semantics, and how consumers subscribe.
- **Security:** input validation, CORS for browser clients, data minimisation and personal data in responses, logging and audit.
- **Gateway integration notes:** routing, auth enforcement, throttling and usage plans, key management, request validation, CORS, logging and tracing, and environments. Vendor-specific only when the gateway is known.

### 4. Write the OpenAPI 3.1 spec

For each operation, the spec must have:
- `operationId`, plus `x-sdd-id: API-xx`;
- tags;
- security requirements, with scopes;
- request and response schemas, with examples;
- the error responses that reference the shared Problem schema;
- headers: `Idempotency-Key`, `RateLimit-*`, `Retry-After`, and `Deprecation`/`Sunset` where relevant.

Also include:
- **Components:** `securitySchemes`, a reusable `Problem` schema and responses, and pagination parameters.
- **Webhooks** under `webhooks:`.
- **Unknown policy numbers** as `x-` extensions set to `TBD`.

### 5. Ask clarifying questions

Ask in one batch:
- audience;
- auth and scopes;
- limit numbers;
- the versioning scheme;
- the gateway;
- existing consumers;
- deprecation period;
- any SDD design-change questions.

Then **wait for the answers**. If you can't ask, record assumptions, keep the numbers TBD, and list the questions.

### 6. Check before saving

- **Coverage:** every in-scope SDD `API-` maps to exactly one operation, and nothing extra. Any exposed subset is explained.
- **Names:** resource and field names match the domain model, with no synonyms.
- **Errors:** every `RULE-`, `TR-` and SDD error case has an error code. Error responses use the Problem schema.
- **Numbers:** none invented. TBDs are listed in Open Questions.
- **Spec validity:** it parses, references resolve, and a linter ran if available. Examples are synthetic.
- **Consistency:** it matches `api-conventions.md`, or the deviations are justified in the document.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 7. Save

- **Location:** default `docs/api/API-<ref>-<slug>.md` and `docs/api/openapi/<api-name>.yaml`. Create the folders if needed.
- **Revisions:** if the documents already exist, this is a revision. Confirm it with the user, bump the version (and the API version, per policy, if the contract changes), add a change-log row, and keep the IDs.
- **Commits:** don't commit unless asked.

### 8. Report back

Give:
- the paths;
- the audience;
- the number of operations, mapped to SDD `API-` IDs;
- the auth and key-rotation summary;
- the rate-limit tiers (or TBD);
- the error codes count;
- the versioning scheme;
- webhooks;
- the gateway notes (vendor-neutral, or specific);
- the spec validation result;
- any design-change questions for the SDD;
- the assumptions not yet confirmed;
- the top open questions.
- the document's word count

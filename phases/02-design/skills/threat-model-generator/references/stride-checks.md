# STRIDE Checks by Element

Ask these per element and per boundary-crossing flow. They are prompts, not a checklist to fill: write a threat only when the design gives it a real path.

## Entry points (web app, API, webhook, form, file upload)

- **S:** How is the caller identified? Can a token, session, API key or webhook signature be forged, replayed or reused across environments? Are there unauthenticated routes that should not be?
- **T:** Is every input validated on the server (type, size, format)? Can a client-set field (price, role, user ID, tenant ID) change server behaviour? Are uploads checked for type and size and kept away from execution paths?
- **R:** Are security-relevant actions logged with who, what and when, without logging secrets or personal data?
- **I:** Do errors, logs or responses leak stack traces, internal IDs, other users' data or secrets? Is every object access checked for ownership (BOLA, `API1:2023`)?
- **D:** Is there a rate limit, size limit, timeout or quota? Is the size limit enforced on the bytes read, or only on a header the client sets (`Content-Length`)? Can one request trigger expensive work (email, LLM call, report)?
- **Allow-lists and verification settings:** do production allow-lists (CAPTCHA hostnames, CORS origins, redirect URIs, webhook sources) include `localhost`, preview or wildcard entries an attacker could use?
- **E:** Can a normal user reach an admin function or another tenant's data? Is authorisation checked on the server for every action, not only hidden in the UI?

## Third-party services (payments, email/SMS, identity provider, LLM, storage SaaS)

- **S:** Is the third party authenticated to us (webhook signatures, mTLS) and we to it (keys scoped and stored as secrets)?
- **T:** Is what comes back validated before use? For an LLM, can user or document content steer it (`LLM01:2025`)?
- **I:** What personal data is sent, and is it the minimum? Where is it stored and for how long (data residency)?
- **D:** What happens when it is down or rate-limits us: queued, retried, or lost silently?
- **E:** Are its credentials scoped to what we need, or account-wide?

## Data stores (database, bucket, cache, queue, spreadsheet)

- **T / I:** Who can read and write, from where? Is it private by network and by policy? Encrypted at rest? Backups protected the same way?
- **I:** Are secrets, tokens or personal data stored in clear? Is retention defined?
- **R:** Can changes be traced? Is there point-in-time recovery?
- **E:** Does the application connect with more privilege than it needs (owner role, `*` policies)?

## Admin and operator paths (admin console, back office, support tools, scripts)

- **S / E:** Separate, stronger authentication (MFA, SSO)? Reachable from the internet at all? Role checks on every action?
- **R:** Are admin actions audited?

## Build and deploy (CI/CD, IaC, secrets, environments)

- **T:** Can a pull request from a fork run with secrets (`pull_request_target`, untrusted checkout)? Are dependencies and actions pinned?
- **I:** Are secrets in variables or a secret store, never in code, logs or the client bundle? Do preview environments use production secrets or data?
- **E:** Do deploy credentials have least privilege? Can a developer change production without review?

## Client side (browser, mobile)

- **T / I:** Anything secret in the bundle (only keys designed to be public)? Tokens stored safely? Content Security Policy for user-supplied content?
- **S:** Clickjacking, CSRF on cookie-authenticated actions, CORS that reflects any origin with credentials?

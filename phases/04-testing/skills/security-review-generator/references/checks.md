# Security Review Checks

What to look for in each area, with the patterns that usually reveal it. Report a finding only with evidence in this repository.

## Code

| Check | Look for | OWASP |
|---|---|---|
| Authentication | Tokens decoded but not verified (`jwt.decode` without verify, `verify` without pinned `algorithms`), hard-coded or default credentials, missing rate limit or lockout on login and reset, weak password hashing (MD5, SHA-1, unsalted), long-lived sessions with no rotation | A07, ASVS V2/V3 |
| Authorisation | Handlers that load an object by ID without checking the owner or tenant, role checks only in the UI, admin routes without a role check, client-supplied `role`, `isAdmin`, `userId`, `tenantId` or price trusted by the server | A01, API1/API5:2023, ASVS V4 |
| Injection | SQL or NoSQL built by string concatenation or template literals, shell commands built from input (`exec`, `subprocess(shell=True)`), template injection, `eval`, unsafe deserialisation (`pickle.loads`, `yaml.load` without SafeLoader, Java native serialisation) | A03, A08, ASVS V5 |
| Output and browser | Unescaped user content (`dangerouslySetInnerHTML`, `innerHTML`, `|safe`), missing CSP, CORS that reflects any origin or uses `*` with credentials, CSRF on cookie-authenticated state changes, missing security headers | A03, A05, ASVS V14 |
| Files and SSRF | Uploads without type and size checks or stored under the web root, path traversal (`../` from input into a path), server fetching a user-supplied URL without an allow-list | A01, A10, ASVS V12 |
| Crypto | `Math.random`/`random` for tokens, hard-coded keys or IVs, ECB mode, disabled TLS verification (`rejectUnauthorized: false`, `verify=False`) | A02, ASVS V6, V9 |
| Errors and logging | Stack traces or internal errors returned to clients, debug mode in production (`debug=True`, `NODE_ENV` not production), secrets, tokens, passwords or personal data in logs, no audit trail for admin and auth events | A05, A09, ASVS V7 |
| LLM features | User or document text concatenated into prompts that can call tools or reach data, model output trusted as code or SQL, secrets in prompts | LLM01, LLM02, LLM05, LLM06:2025 |

## Secrets

- Literal keys, tokens, passwords and connection strings in code, config, `.env` files committed, test fixtures that look real, Docker build args, IaC variables with defaults.
- Git history: a secret removed in a later commit is still exposed (`git log -p -S <prefix>` locally, or gitleaks with history).
- The client bundle: any non-public key in front-end code or `NEXT_PUBLIC_`/`VITE_`/`REACT_APP_` variables.
- Recommend rotation for any real-looking secret; deleting the line doesn't revoke it.

## Dependencies and supply chain

- Known vulnerabilities from the ecosystem's audit (needs a lockfile; without one, say so and list the pinned versions you can see).
- Packages far behind, deprecated or unmaintained; packages with install scripts from unknown publishers; typosquat-looking names.
- Unpinned ranges for security-sensitive packages; no lockfile committed.
- Base images with `latest` tags or end-of-life OS versions.
- Reachability: say whether the vulnerable function is used when you can tell, and rate on what is known.

## IaC and cloud config

| Check | Look for |
|---|---|
| Identity | `"Action": "*"` or `"Resource": "*"` on application roles, inline admin policies, long-lived access keys, wildcard trust policies |
| Network | Security groups or firewall rules open to `0.0.0.0/0` or `::/0` on admin ports (22, 3389, database ports), public load balancers for internal services |
| Storage | Buckets or containers with public ACLs or policies, public access block disabled, no encryption, no versioning for important data |
| Databases | `publicly_accessible = true`, encryption at rest disabled, no backups, default admin users |
| Logging and audit | No CloudTrail, activity log or audit log; access logs disabled on public endpoints; log retention for personal data longer than the stated rule |
| Kubernetes and containers | `privileged: true`, running as root, `hostNetwork`, secrets in ConfigMaps or plain env, no resource limits, `latest` images |

## CI/CD

- `pull_request_target` or `workflow_run` that checks out the pull request's code and runs it with secrets.
- Third-party actions pinned to a tag or branch rather than a commit SHA, for workflows with secrets.
- `permissions:` missing or `write-all` on workflows that don't need it.
- Secrets echoed, written to artifacts, or passed on command lines that get logged.
- Deploys to production with no required review or protected environment.

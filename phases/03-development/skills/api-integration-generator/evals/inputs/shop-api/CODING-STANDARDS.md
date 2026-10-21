# Coding Standards: shop-api (excerpt, v1.0 Approved)
| ID | Rule |
|---|---|
| STD-NAM-01 | Files and functions camelCase; types and classes PascalCase; env vars UPPER_SNAKE_CASE |
| STD-STR-01 | Integrations live in `src/integrations/<provider>/` (client.ts, types.ts, auth.ts, webhooks.ts) |
| STD-ERR-01 | Throw domain errors from `src/errors.ts`; never let raw fetch/HTTP errors escape a module |
| STD-LOG-01 | Use `src/logger.ts`; never log secrets, tokens or customer personal data |
| STD-SEC-01 | Secrets only from env vars via `src/config.ts`; list names in `.env.example` |
| STD-DEP-01 | New dependencies need tech-lead approval; prefer Node built-ins (`fetch`, `crypto`) |
| STD-TST-01 | Vitest in `tests/`; mock HTTP with `vi.fn()`/`vi.stubGlobal('fetch', …)`; no network in tests |

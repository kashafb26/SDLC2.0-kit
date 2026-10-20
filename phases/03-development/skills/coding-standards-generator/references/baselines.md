# Baseline Conventions (fill gaps only)

Use these only where the project has no `Enforced` or `Observed` convention. Mark rules taken from here `Baseline (<source>)`. For stacks not listed, use the language's dominant community guide and cite it: e.g. PEP 8 and the Ruff defaults for Python, Effective Go plus `gofmt` for Go, Google Java Style for Java, the Rust API Guidelines plus `rustfmt` for Rust, and Microsoft's .NET naming guidelines for C#.

## JavaScript / TypeScript (incl. React, Next.js)
- **Naming:**
  - React components and their files: `PascalCase` (`ContactForm.jsx`).
  - Hooks: `useX`.
  - Functions and variables: `camelCase`. Module-level constants: `UPPER_SNAKE_CASE`.
  - Non-component modules: `camelCase` or `kebab-case` files. Pick one per project; ask if the code is mixed.
  - Environment variables: `UPPER_SNAKE_CASE`. Client-exposed ones in Next.js must start with `NEXT_PUBLIC_`, and must never hold secrets.
- **Next.js App Router:**
  - Server components by default. Add `'use client'` only where state, effects or browser APIs are needed.
  - Read secrets only on the server.
  - Route handlers live in `app/api/<name>/route.(js|ts)`, and their responses use consistent status codes.
- **Formatting and linting:** a formatter (Prettier) plus ESLint with the framework config (`eslint-config-next`). Never hand-format against the tool.
- **Errors:**
  - Wrap network calls in `try`/`catch` and give the user a recoverable error state, never an endless spinner.
  - Don't show raw error messages to users.
- **Security:** validate input on the server, never trust the client, keep secrets out of client bundles, and avoid `dangerouslySetInnerHTML` unless the input is sanitised.
- **Testing:**
  - Unit and component tests: Vitest or Jest with Testing Library, next to the code (`*.test.(js|ts)x?`) or in `__tests__/`.
  - E2E: Playwright in `e2e/` or `tests/e2e/`. Select elements by role or label, and use `data-testid` only as a fallback.
  - Each AC has at least one test that names the AC ID.
- **Accessibility:** every input has a label, interactive elements are keyboard reachable, and status messages use `role="status"` or `aria-live`.

## Python
- **Naming:** `snake_case` modules, functions and variables. `PascalCase` classes. `UPPER_SNAKE_CASE` constants.
- **Tooling:** Ruff for linting and formatting, type hints on public functions, and mypy or pyright where adopted. pytest for tests, in `tests/test_*.py`.
- **Errors:** catch specific exceptions only (no bare `except:`), and log with context.

## SQL / Databases
- **Naming:** `snake_case` tables and columns. Pick one of plural or singular table names and stick to it. Primary key `id`. Foreign keys `<entity>_id`. Timestamps `created_at` and `updated_at`.
- **Migrations:** every schema change is a versioned migration with a rollback, and there are never manual production changes.
- **Domain names:** entity names must match the BRD Domain Model (e.g. `bookings`, not `reservations`).

## Git and PRs (any stack)
- **Branches:** `<type>/<issue-id>-<short-slug>`, where type is one of `feat`, `fix`, `chore`, `docs`, `test` or `refactor`.
- **Commits:** Conventional Commits, `<type>(<scope>): <summary>`, with the issue ID in the body or summary.
- **PRs:** one issue per PR, about 400 changed lines or fewer, a linked spec, an AC checklist, green CI, and at least one approval from someone other than the author.

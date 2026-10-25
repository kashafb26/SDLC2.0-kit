# Stack Defaults

**Use the project's stack first:** the SDD's technology choices, the environment intake (`LAND-`), or the codebase (`package.json`, `pyproject.toml`, framework config). Match its framework, language and styling so that what the customer sees is believable and the team can read it. Use the default below only when there is no stack, and say so in the brief.

## Default (no project stack)

| Need | Default | Why |
|---|---|---|
| `clickable`, no stack, no preview deploy needed | Plain HTML + CSS + JavaScript (no build, no dependencies), opened straight from `index.html` | Nothing to install, so it can be shown without a go-ahead to install and works offline in the session |
| UI (otherwise) | Next.js (App Router) + React + TypeScript | One command to run, file-based routes, easy preview deploys |
| Styling | Tailwind CSS | Fast, consistent layouts without a design system |
| Mock data (`clickable`) | A typed seed file (`data/seed.ts`) held in React state or `localStorage` | No backend; resets on reload |
| Persistence (`poc`) | SQLite through the platform's built-in driver, or a JSON file | No server to set up |
| API (`poc`) | Next.js route handlers | Same project, same deploy |
| Python projects | FastAPI + Jinja or HTMX for UI, SQLite | When the team's stack is Python |

Avoid adding UI kits, state libraries, ORMs or auth providers unless the question being tested needs them.

## Versions

Pin exact versions (no `^`, `~` or `latest`). Use versions you are confident are current stable releases. If you can't confirm them (no network, no go-ahead to install), say in the README that the versions are unverified until the first install, and let the install step confirm them. Don't hand-write a lockfile; the first install creates it.

## Layout

```
prototypes/<name>/
  README.md            what it is, banner text, how to run, FAKE- list, "not for production"
  .env.example         poc only: variable names, empty values
  data/seed.ts         synthetic data
  app/ or src/         one folder per screen or route
  scripts/measure.*    poc only: how each SC- criterion is measured
```

## The banner

Every screen renders a fixed, visible banner: **"Prototype — not production. Data is fake."** Keep it in one shared layout component so it can't be missed on a new screen.

## Synthetic data

- Names: invented and varied; no real people, no customer staff names unless the user supplies them for the demo.
- Emails: `@example.com` / `@example.org`. Phones: reserved ranges (UK `07700 900000`–`07700 900999`, US `555-01xx`).
- Dates relative to today so the demo always looks current.
- Enough rows to make lists, empty states and edge cases visible (for example one fully booked day).

# Coding Standards Template and Conventions

## Conventions

**Rule IDs** — `STD-<AREA>-NN`, with these area codes:
`STR` structure · `NAM` naming · `STY` style and formatting · `LNG` language/framework practices · `ERR` error handling · `LOG` logging and observability · `SEC` security · `TST` testing · `A11Y` accessibility · `PRF` performance · `DEP` dependencies · `GIT` Git and PR workflow · `DOC` documentation.

**Rule row** — `| ID | Rule | Origin (evidence) | Enforcement | Status |`
- **Origin:** `Enforced (file#rule)` · `Observed (example files)` · `Baseline (style guide)` · `Decided (user, date)`
- **Enforcement:** `Tool: <linter rule / formatter / CI check>` or `Review`
- **Status:** `Active` · `Proposed (Q-xx)` · `Superseded by STD-…`

Give a short do/don't example where the rule isn't obvious.

---

## Template

````markdown
# Coding Standards: <Project>

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | STD-<project-slug> |
| Version / status | 0.1 · Draft — pending team review |
| Date / prepared by | <YYYY-MM-DD> · <author / "Generated with Claude, to be reviewed"> |
| Detail level | brief / standard / full |
| Applies to | <repo / paths> |

Change log — add from the second version: `| Version | Date | Change |`.
Approvals — one row per approver (once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Stack and Scope
Languages, frameworks and versions, package manager, runtime, test tools, linters and formatters, CI. Mark anything absent as "none (see Q-xx)".

## 3. Project Structure (STR)
Folder layout and what goes where (a tree of the main folders), with rules for where new code of each kind goes.

## 4. Naming Conventions (NAM)
| Element | Convention | Example |
|---|---|---|
| Files: components / modules / tests / assets | ... | ... |
| Components, classes, types | ... | ... |
| Functions, variables, constants | ... | ... |
| Routes / API endpoints | ... | ... |
| Environment variables | ... | ... |
| Database tables / columns (if any) | ... | ... |
| Branches, commits | see §13 | |

Followed by the rule rows.

## 5. Style and Formatting (STY)
What the formatter and linter enforce (cite configs), and the few style rules they don't.

## 6. Language and Framework Practices (LNG)
Stack-specific rules, e.g. server vs client components, hooks rules, async patterns, typing, imports and exports.

## 7. Error Handling (ERR)
How errors are raised, caught, wrapped and shown to users. What must never be swallowed.

## 8. Logging and Observability (LOG)
What to log and at which level, what must never be logged (PII, secrets), and correlation IDs if relevant.

## 9. Security (SEC)
Secrets via env vars only, input validation, output encoding, auth checks, dependency hygiene, and the OWASP items relevant to this stack.

## 10. Testing (TST)
Framework, file location and naming, the test pyramid split, **one or more tests per acceptance criterion** (cite AC IDs in test names or descriptions), Playwright/E2E conventions (selectors, test data), the coverage target, and what CI runs.

## 11. Accessibility (A11Y) and Performance (PRF)
Only the rules relevant to this project (e.g. labels, keyboard access, contrast, image sizes, bundle budgets).

## 12. Dependencies (DEP)
How to add a dependency (justification, licence, maintenance), version pinning, and update cadence.

## 13. Git and Pull Requests (GIT)
- **Branches:** `<type>/<issue-id>-<slug>`, e.g. `feat/TASK-03.2-contact-api`
- **Commits:** e.g. Conventional Commits `feat(contact): … (TASK-03.2)`
- **PRs:** size limit (e.g. ≤ ~400 changed lines), template (issue, spec, AC checklist, screenshots or tests), and the review requirement
- **Merge strategy and branch protection**

## 14. Definition of Ready and Definition of Done
**Ready** (before work starts): story and acceptance criteria clear (2–4 testable ACs), dependencies done or mocked, design elements identified, spec approved, sized at half a day or less.
**Done:** all ACs pass with tests, standards met (cite key rule IDs), review approved, CI green, docs updated, deployed to <env>, no new high-severity findings.

## 15. Code Review Checklist
The checks a reviewer applies, each citing rule IDs: correctness against the spec and ACs, tests per AC, naming (STD-NAM-*), error handling (STD-ERR-*), security (STD-SEC-*), logging, accessibility, performance, scope (nothing beyond the issue), and PR hygiene. Use severity levels: `Blocker` · `Major` · `Minor` · `Nit`.

## 16. Enforcement and Recommended Tooling Changes
Proposed config changes to enforce rules automatically (e.g. ESLint rules, Prettier, a CI workflow). These are not applied; the user decides.

## 17. Exceptions
How to deviate from a rule: comment the reason inline, and note it in the PR.

## 18. Assumptions
| ID | Assumption | Impact if wrong | Related question |
|---|---|---|---|

## 19. Open Questions
| ID | Question | Options and recommendation | Affects rules |
|---|---|---|---|
````

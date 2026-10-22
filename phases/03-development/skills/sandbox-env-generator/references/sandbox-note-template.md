# Environment Note Template

````markdown
# Sandbox: <name>

| Field | Value |
|---|---|
| Note ID | SBX-<name> |
| Purpose | Demo / PoC / integration testing — <for whom, what it must show> |
| Owner | <role> (accountable for cost and teardown) |
| Created / expires | <date> / <expires_on> |
| Where | <cloud> · <account / subscription / project (named by the user)> · <region> / Local only |
| Tool | Terraform <version> / CDK <version> / Docker Compose |
| State | Local / remote: <backend and key> |
| Budget | <amount per month> (user) · alert to <role> / TBD |
| Cost per day | <amount> (source, region, retrieved YYYY-MM-DD) / TBD |
| Validation | `terraform validate` ok / `cdk synth` ok / `docker compose config` ok / not run (reason) |

## What's in it
| Component (SDD) | In the sandbox | Sandbox size / stub | Different from production because |
|---|---|---|---|

## How to use it
- Plan: `<command>` (needs credentials)
- Start: `<command>`
- Stop / destroy: `<command>`
- Seed data: `<command>` — synthetic only

## Teardown
How expiry is enforced (scheduled job and how to enable it, or why it can't run with local state), the budget alert, and the manual command.

## Suspicious or sensitive content found
"None found" if clean.

## Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## Open Questions
| ID | Question | Ask (role) | Blocks |
|---|---|---|---|
````

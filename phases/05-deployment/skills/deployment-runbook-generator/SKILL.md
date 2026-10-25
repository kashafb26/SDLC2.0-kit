---
name: deployment-runbook-generator
description: Write a deployment runbook for a release, sized to the project — from a one-page checklist for auto-deploy-on-merge apps to a full runbook for releases with migrations, infrastructure, integrations or on-prem steps — with pre-deploy checks, ordered steps each with verification and rollback, config/env vars by name only, rollback triggers and plan, post-deploy smoke checks traced to test cases, monitoring/hypercare and communication, plus an optional change-request block. Never executes anything. Crisp by default: each fact once, no padding. Run only when explicitly invoked with /deployment-runbook-generator.
disable-model-invocation: true
argument-hint: "<version or ref> [target env] ['change request']"
---

# Deployment Runbook Generator

Write down exactly how a release gets to production **and how to undo it**, so the people deploying don't improvise under pressure. A good runbook is sized to the release:
- An app that deploys automatically on merge needs a one-page checklist.
- A release with database migrations, scheduled jobs, payment webhooks or on-prem servers needs ordered steps, checks after each step, and a tested way back.

## Phase hand-off (SDLC 2.0 — 05 Deployment)

- **Consumes:**
  - **SDD:** the deployment and configuration section (environment variables, infrastructure, migrations, rollout, rollback), infrastructure ADRs and integrations.
  - **Estimate:** the `INF-` resources and environments.
  - **Backlog:** the release wave and its `INFRA` tasks.
  - **Test plan:** environments (`ENV-`) and smoke checks, if a plan exists.
  - **Test cases:** the P1 cases for post-deploy smoke checks, if they exist.
  - **Coding standards:** Git and merge rules.
  - **The codebase's deploy configuration:** e.g. `vercel.json`, `Dockerfile`, CI workflows, migration folders, package scripts.
  - **The readiness report,** if it exists.
- **Produces:** `docs/release/RUNBOOK-<version>-<slug>.md`, with stable IDs:
  - `CHK-`: pre-deploy checks;
  - `STEP-`: deployment steps;
  - `RB-`: rollback steps;
  - `SMK-`: smoke and post-deploy checks.
- **Next:** the deploy owner executes the runbook after a Go from `release-readiness-checker`. Lessons and incidents feed into Maintenance.

## Ground rule: don't assume, ask

1. **Ask before assuming** anything you'd otherwise have to guess:
   - the target environments and how deploys happen today (CI/CD, a console, manual);
   - who has access;
   - the deployment window;
   - backup and restore capability;
   - the rollback triggers and thresholds;
   - who to notify.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`). A step that depends on an unknown (e.g. an unconfirmed firewall rule) is marked `Blocked (Q-xx)`.

## Size the runbook to the release

- **Lite**, a one-page checklist, when all of these hold:
  - deploys happen automatically on merge (e.g. Vercel or Netlify);
  - there are no schema or data migrations;
  - there are no infrastructure changes;
  - rollback is "revert or redeploy the previous build".

  It covers: pre-merge checks, environment variables to set, merge, verify the deploy, smoke checks, rollback.
- **Full** when there are any of: migrations, new infrastructure, manual steps in other systems (e.g. deploying a script to a third-party platform), integrations needing configuration (webhooks, keys, DNS, firewall), scheduled jobs, data backfills, on-prem servers, or a maintenance window.

State the chosen size and why at the top. Don't pad a Lite release with Full sections.

## Do not do this

- **Don't execute anything.** The runbook describes the steps; people run them. Read-only inspection of the repo and config is fine.
- **Don't invent infrastructure, commands or hosts.** Use what the SDD, estimate, codebase or user state. Unknown hostnames, URLs, cluster names and console paths become placeholders (`<staging-host>`) plus a question. Never invent IP addresses.
- **Don't write a step without a check and a way back.** Each `STEP-` has a verification ("how do we know it worked") and a rollback. If a step can't be undone, such as a destructive migration or sending emails, mark it **Irreversible**. Require a backup or a go/no-go checkpoint before it.
- **Don't copy secrets.** Name environment variables and secrets (e.g. `TURNSTILE_SECRET_KEY`), say where they're set, and never include values.
- **Don't change the design.** If the SDD's rollout or rollback approach is missing or unsafe, raise it as a question or risk. Don't silently redesign it.
- **Don't add change-management bureaucracy unless asked.** Include the change-request block only when the user asks for it or the organisation requires it.
- **Don't repeat steps per environment.** Write the steps once and put environment differences in a small table or in the step's note.

## Workflow

### 1. Read the inputs in full

**Read:**
- the SDD (especially deployment, configuration, migrations, integrations and cross-cutting concerns);
- the estimate's infrastructure items;
- the backlog's release wave and `INFRA` tasks;
- the test plan and test cases, if they exist;
- the readiness report, if it exists.

**Inspect the codebase's deploy setup:**
- CI workflows;
- hosting config;
- Dockerfiles;
- migration tooling;
- `package.json` scripts;
- `.env.example`.

**If you can't access an input, ask for it.**

### 2. Choose the size and outline the steps

Decide Lite or Full. Then order the work so it's safe:
- configuration and secrets before code that needs them;
- backward-compatible (expand) migrations before code, and destructive (contract) changes after;
- external systems (relays, webhooks, DNS) before the app depends on them;
- feature flags off, then deploy, then flags on;
- go/no-go checkpoints before irreversible steps.

### 3. Define verification, rollback and monitoring

- **Per step:** a verification and a rollback, or the Irreversible flag plus its safeguard.
- **Rollback plan:**
  - **Triggers:** use thresholds from the NFRs or SDD, or `TBD (Q-xx)`.
  - **Decision owner.**
  - **Steps:** in reverse order.
  - **Data considerations:** what can't be rolled back.
- **Smoke checks (`SMK-`):** each cites the `TC-` or `AC-` IDs it checks, if test cases exist.
- **Hypercare:** what to watch, and for how long.

### 4. Ask clarifying questions

Ask in one batch:
- the deploy mechanism and access;
- the window;
- backup and restore;
- the rollback thresholds;
- unknown hosts and URLs;
- the notification list;
- whether a change request is needed.

Then **wait for the answers**. If you can't ask, use placeholders and assumptions, and mark the dependent steps `Blocked (Q-xx)`.

### 5. Write the runbook

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding.

Follow `references/runbook-template.md`, using only the sections the chosen size needs.

### 6. Check before saving

- **Steps:** every `STEP-` has a verification and a rollback, or Irreversible plus a safeguard.
- **Secrets:** there are no secret values, invented hosts or invented IPs.
- **Order:** config, external systems, migrations, code, flags, smoke checks.
- **Smoke checks:** they trace to TCs or ACs where these exist.
- **Size:** the size matches the release, and nothing is padded.
- **Change request:** included only if asked.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 7. Save

- **Location:** default `docs/release/RUNBOOK-<version>-<short-kebab-slug>.md`. Create the folder if needed.
- **Updates:** confirm with the user, bump the version and keep the IDs.
- **Commits:** don't commit unless asked.

### 8. Report back

Include:
- the path;
- the chosen size and why;
- the number of steps;
- the irreversible steps and their safeguards;
- the rollback triggers (or TBD);
- blocked steps and their questions;
- prerequisites still open (access, keys, firewall, backups);
- the suggestion to run `/release-readiness-checker` before deploying.
- the document's word count

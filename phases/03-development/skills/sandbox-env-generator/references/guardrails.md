# Sandbox Guardrails Checklist

Check every item before saving. Each one prevents a real, common failure.

| Area | Rule | Why |
|---|---|---|
| Isolation | Own directory and state; own isolation unit (AWS sandbox account or OU, Azure resource group, GCP project) where possible | A sandbox mistake can't reach production, and teardown is one unit |
| Production | No edits to production IaC, state, backends, workspaces or pipelines | Generated code must never change what's live |
| Size | Smallest working size: single zone, burstable or serverless tiers, minimum instances, scale to zero, no replicas, short or no backups | Sandboxes copied from production are where surprise bills come from |
| Exposure | Data stores private; no `0.0.0.0/0` except a deliberate app or load-balancer endpoint; HTTPS where exposed; least-privilege roles | Demo databases on the internet get found |
| Secrets | Generated in the platform or referenced by name; never in files, variables with defaults, outputs or logs | Files get committed and shared |
| Data | Synthetic seed data only, shaped by the data model; `@example.com`, fake IDs | Real data in a sandbox is a breach waiting to happen |
| Tags | `owner`, `project`, `environment=sandbox`, `expires_on` on everything (default tags/labels where the provider supports them) | Cost tracking and the teardown job depend on them |
| Expiry | `expires_on` from a variable, never `timestamp()`; a scheduled teardown; a budget alert | Tags alone delete nothing; `timestamp()` causes a diff on every run |
| Teardown | One documented command; a scheduled job (disabled until the user enables it) that destroys expired sandboxes; it needs remote state to work from CI | Forgotten sandboxes are the commonest waste |
| Versions | Providers, modules and images from lockfiles, the registry or docs; otherwise a minimum constraint for the features used plus the committed `.terraform.lock.hcl` from the first init; never `latest` | Reproducible, and no surprise upgrades |
| Cost | Cost per day from a dated pricing source or `TBD`; budget ceiling from the user | No invented numbers |
| Commands | Only read-only checks without go-ahead; plan after go-ahead; never apply, deploy or destroy | The user stays in control of their account |

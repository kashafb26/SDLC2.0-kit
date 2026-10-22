# Terraform Patterns for Sandboxes

Use the project's existing provider versions and conventions. If the Terraform MCP server is configured, use it to check current resource arguments; otherwise rely on the lockfile and validate.

## Layout

```
infra/sandbox/<name>/
  versions.tf      # required_version, required_providers: exact versions from the project's lockfile or the registry; otherwise
                   # a minimum constraint for the features used (e.g. ">= 5.0"), and commit the .terraform.lock.hcl from the first init
  providers.tf     # provider with default tags/labels
  variables.tf     # owner, project, expires_on, region/location, budget, alert_email — no defaults for account-specific values
  main.tf          # components at sandbox size
  budget.tf        # budget + alert
  outputs.tf       # URLs and names only, never secrets
  README.md        # up / down / plan commands
```

State: local by default (`terraform.tfstate` git-ignored), or a separate remote backend key or workspace the user names. Never the production backend. Note: a scheduled teardown from CI needs remote state.

## Variables

```hcl
variable "owner"       { type = string }
variable "project"     { type = string }
variable "expires_on" {
  type = string
  validation {
    condition     = can(regex("^\\d{4}-\\d{2}-\\d{2}$", var.expires_on))
    error_message = "Use YYYY-MM-DD."
  }
}
variable "alert_email" { type = string }
variable "monthly_budget" { type = number } # from the user; no default
```

## Tags and labels

- **AWS:** `provider "aws" { region = var.region  default_tags { tags = local.tags } }`
- **Azure:** no provider default tags; put `tags = local.tags` on the resource group and every resource.
- **GCP:** `provider "google" { project = var.project_id  region = var.region  default_labels = local.labels }` (label values: lowercase, no dots).

```hcl
locals {
  tags = { owner = var.owner, project = var.project, environment = "sandbox", expires_on = var.expires_on }
}
```

## Budgets

- **AWS:** `aws_budgets_budget` (COST, MONTHLY, `limit_amount = var.monthly_budget`) with a `cost_filter { name = "TagKeyValue" values = ["user:project$${var.project}"] }` (the tag must be activated as a cost allocation tag) and `notification` blocks (ACTUAL and FORECASTED, PERCENTAGE thresholds) to `subscriber_email_addresses = [var.alert_email]`. Budget alerts lag by hours; they're a backstop, not a kill switch.
- **Azure:** `azurerm_consumption_budget_resource_group` scoped to the sandbox resource group, with `notification` to `contact_emails`.
- **GCP:** `google_billing_budget` with `budget_filter { projects = ["projects/${var.project_number}"] }`, `threshold_rules`, and notification channels (needs the billing account ID from the user).

## Sandbox sizing defaults (adjust to what the demo needs)

| Concern | AWS | Azure | GCP |
|---|---|---|---|
| Containers | ECS Fargate, desired count 1, smallest CPU/memory that runs; or App Runner | Container Apps, `min_replicas = 0` | Cloud Run, `min_instance_count = 0` |
| Database | RDS single-AZ, burstable class, `multi_az = false`, `publicly_accessible = false`, `manage_master_user_password = true`, `deletion_protection = false`, `skip_final_snapshot = true` | Flexible Server, burstable SKU, no HA, private access | Cloud SQL zonal, shared-core or small tier, private IP |
| Storage | S3 with public access blocked, `force_destroy = true`, lifecycle expiry | Storage account, public access disabled | Bucket with uniform access, `force_destroy = true` |
| Network | One VPC, private subnets for data; avoid NAT gateways unless needed (VPC endpoints instead) | One VNet | Default or one VPC; Private Google Access |
| Logs | Short retention (e.g. 7 days) — confirm | Short retention | Short retention |

## Teardown job (disabled until enabled)

A scheduled CI workflow that runs `terraform destroy` when today is after `expires_on`. Gate it on a repository variable (e.g. `if: vars.SANDBOX_TEARDOWN_ENABLED == 'true'`), authenticate with OIDC (no long-lived keys), use the sandbox's remote state, and print what it will destroy first. If state is local, say the scheduled job can't work and rely on the `sandbox-down` script, the budget alert and a calendar reminder, recorded in the note.

## Validate (no credentials needed)

```
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
```

`terraform plan` needs credentials: only after the user's go-ahead, with the account they name.

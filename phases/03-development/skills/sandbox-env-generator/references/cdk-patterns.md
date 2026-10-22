# AWS CDK Patterns for Sandboxes

Use the project's CDK language, version and construct conventions.

- **App and stack:** one stack per sandbox, named with the project and sandbox name; `env` account and region from context or environment variables the user sets, never hard-coded.
- **Tags:** `Tags.of(app).add('owner', owner)` and the same for `project`, `environment=sandbox`, `expires_on` (from context, e.g. `-c expiresOn=2026-12-01`).
- **Removal:** `removalPolicy: RemovalPolicy.DESTROY` on data resources; S3 buckets with `autoDeleteObjects: true` and `blockPublicAccess: BlockPublicAccess.BLOCK_ALL`.
- **Secrets:** RDS `credentials: rds.Credentials.fromGeneratedSecret('app')`; reference existing secrets with `Secret.fromSecretNameV2`. Never put values in context or code.
- **Database:** `multiAz: false`, burstable instance type, `publiclyAccessible: false`, in private subnets; `deletionProtection: false`.
- **Budget:** `new budgets.CfnBudget(...)` with a COST/MONTHLY limit from context and email subscribers.
- **Teardown:** the same gated scheduled workflow as Terraform, running `cdk destroy --force` for the sandbox stack only after `expiresOn`.
- **Validate:** `cdk synth` (no credentials needed unless the app uses lookups such as `Vpc.fromLookup`; avoid lookups in sandboxes or say they need credentials). `cdk diff` and `cdk deploy` need credentials: diff only after the user's go-ahead; never deploy.

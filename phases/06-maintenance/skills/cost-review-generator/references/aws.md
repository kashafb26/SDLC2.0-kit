# AWS

## Official read-only tools (only with the user's go-ahead)

| Source | How | Gives |
|---|---|---|
| AWS Labs Billing and Cost Management MCP server | If configured in the session | Cost Explorer, Cost Optimization Hub, Compute Optimizer, budgets, pricing |
| Cost Explorer | `aws ce get-cost-and-usage --time-period Start=…,End=… --granularity MONTHLY --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE` | Spend by service |
| Cost Optimization Hub | `aws cost-optimization-hub list-recommendations` | Rightsizing, idle, commitments, gp2→gp3, Graviton |
| Compute Optimizer | `aws compute-optimizer get-ec2-instance-recommendations` (also `get-lambda-function-recommendations`, `get-ebs-volume-recommendations`) | Rightsizing from utilisation |
| Trusted Advisor | `aws support describe-trusted-advisor-checks --language en` (needs Business or Enterprise Support) | Idle and underused resources |
| Pricing | `aws pricing get-products --region us-east-1 --service-code …`, or the public pricing pages | Prices to cite (with date and region) |

Use the profile and account the user names. Record each call.

## Mapping the checks

| Area | IaC to read | Common findings |
|---|---|---|
| Compute | `aws_instance`, `aws_autoscaling_group`, `aws_ecs_service`, `aws_lambda_function` (memory, timeout, provisioned concurrency), `aws_eks_node_group` | Older generations; x86 where Graviton works; provisioned concurrency without a latency NFR; staging sized like prod |
| Storage | `aws_s3_bucket_lifecycle_configuration`, `aws_ebs_volume` (`type`), `aws_db_instance` (`allocated_storage`, `backup_retention_period`), `aws_dynamodb_table` (`billing_mode`) | No lifecycle or Intelligent-Tiering; `gp2` instead of `gp3`; versioning without noncurrent-version expiry; provisioned DynamoDB far above traffic |
| Data transfer | `aws_nat_gateway`, `aws_vpc_endpoint`, `aws_cloudfront_distribution` | NAT carrying S3 or DynamoDB traffic with no gateway endpoint (gateway endpoints for S3 and DynamoDB have no hourly charge); cross-AZ chatter; no CloudFront for static assets |
| Queries | DynamoDB `Scan`, RDS queries in loops, Athena `SELECT *` on unpartitioned data | Scans instead of queries; Athena without partitions or columnar formats |
| Telemetry | `aws_cloudwatch_log_group` (`retention_in_days`), Lambda and app log levels, custom metrics, X-Ray sampling | Log groups with no retention (never expire); debug in prod; high-cardinality custom metrics or EMF dimensions |

## Watch for NFR conflicts

- **Multi-AZ** RDS, ElastiCache or NAT per AZ: usually required by an availability NFR. Trade-off, not a cut.
- **Backup retention and cross-region replicas:** usually tied to RPO and RTO NFRs.
- **Provisioned concurrency:** may be the answer to a cold-start latency NFR.

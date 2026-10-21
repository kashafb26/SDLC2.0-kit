# Google Cloud

## Official read-only tools (only with the user's go-ahead)

| Source | How | Gives |
|---|---|---|
| Gemini Cloud Assist MCP server (preview; availability varies) | If configured in the session | Cost breakdowns, idle and underused resources |
| Recommender | `gcloud recommender recommendations list --project=… --location=… --recommender=google.compute.instance.MachineTypeRecommender` (also `google.compute.instance.IdleResourceRecommender`, `google.compute.disk.IdleResourceRecommender`, `google.cloudsql.instance.OverprovisionedRecommender`) | Rightsizing and idle resources |
| Billing export | Cloud Billing export to BigQuery (if the project has it), queried read-only | Spend by service, SKU, label |
| BigQuery dry runs | `bq query --dry_run --use_legacy_sql=false '…'` | Bytes a query would scan, without running it |
| Pricing | Cloud Billing Catalog API or the public pricing pages and calculator | Prices to cite (with date and region) |

Use the project the user names. Record each call.

## Mapping the checks

| Area | IaC to read | Common findings |
|---|---|---|
| Compute | `google_cloud_run_v2_service` (min instances, CPU always allocated), `google_compute_instance` (machine type), GKE node pools (autoscaling, Spot), Cloud Functions | Min instances > 0 without a latency NFR; CPU always allocated for request-driven services; dev sized like prod |
| Storage | `google_storage_bucket` (`lifecycle_rule`, storage class, versioning), persistent disk types, Cloud SQL (tier, HA, backups) | No lifecycle to Nearline/Coldline/Archive; versioning without noncurrent cleanup; pd-ssd with no performance NFR |
| Data transfer | Cloud NAT, Private Google Access, bucket vs compute location, Cloud CDN | Buckets in a different region from their readers; NAT carrying Google API traffic that Private Google Access would handle |
| Queries | BigQuery SQL in code, scheduled queries, table definitions (`time_partitioning`, `clustering`, `require_partition_filter`) | `SELECT *`; no partition filter; unpartitioned large tables; no `maximum_bytes_billed`; Firestore queries in loops |
| Telemetry | Logging buckets (retention), log sinks and exclusions, log levels, custom metrics labels, Cloud Trace sampling | Debug logs in prod; no exclusions for noisy health checks; custom retention beyond requirements; high-cardinality labels |

## Watch for NFR conflicts

- **Cloud SQL HA and regional resources:** usually tied to availability NFRs.
- **Multi-region buckets and datasets:** may be a residency or recovery requirement.
- **Min instances:** may be the answer to a cold-start latency NFR.

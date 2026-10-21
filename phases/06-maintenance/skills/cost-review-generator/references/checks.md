# Cost Checks (provider-neutral)

Look for each pattern in the code, the IaC and the documents. The cloud references map them to services.

## Compute

| Check | Where to look | Watch for |
|---|---|---|
| Sizing vs stated load | IaC instance, node, plan or SKU sizes; BRD/SDD load figures | Sizes far above the documented load. Without load figures it's a question, not a finding. |
| Always-on vs scale-to-zero | Container and serverless settings | Minimum instances > 0, always-ready or provisioned concurrency without a latency NFR that needs it |
| Autoscaling | Min/max replicas, scaling targets | Min equals max; min sized for peak |
| Non-production environments | Per-environment variables | Staging or dev the same size as prod; running 24/7 with no schedule |
| Generation and architecture | Instance families, runtimes | Old generations; x86 where ARM is supported by the runtime |
| Serverless settings | Memory, timeout, concurrency | Maximum memory or timeout "just in case" |
| Commitments | Account data only | Steady usage with no commitment. Never recommend buying from repository data alone. |

## Storage

| Check | Where to look | Watch for |
|---|---|---|
| Lifecycle and tiering | Bucket or container rules | No lifecycle on growing data (uploads, exports, logs) |
| Retention | Backup, snapshot and versioning settings; BRD retention NFRs | Retention longer than any stated requirement; versioning with no expiry for old versions |
| Volume and disk types | Disk definitions | Older or premium types with no performance NFR that needs them |
| Orphans | IaC and account data | Unattached disks, old snapshots, unused IPs (account data, or IaC that creates them unconditionally) |
| Databases | DB sizes, provisioned capacity or throughput | Provisioned throughput far above documented traffic; replicas with no read traffic |

## Data transfer

| Check | Where to look | Watch for |
|---|---|---|
| NAT | Network IaC | A NAT gateway per zone carrying traffic to the provider's own services, where a private or gateway endpoint would do |
| Cross-zone and cross-region | Topology, replication, client and server placement | Chatty services in different zones or regions; replication with no recovery NFR that needs it |
| Internet egress | Static assets, downloads, API responses | Large assets served from origin with no CDN; uncompressed responses |
| Caching | HTTP cache headers, CDN config | `no-store` on cacheable content |

## Query patterns

| Check | Where to look | Watch for |
|---|---|---|
| N+1 | Loops that call the database or another service | A query inside a loop over results |
| Unbounded scans | Queries without limits, filters or pagination | `findAll`, full scans, cross-partition queries |
| Billed-per-byte stores | Analytics SQL | `SELECT *`; no partition or cluster filter; scheduled queries over all history |
| Indexes | Schema and migrations vs query filters | Filters on columns with no index |
| Polling | Timers, cron, client intervals | Frequent polling where an event or webhook exists |
| Chatty calls | Service clients | Per-item calls where a batch API exists |
| Caching | Reads of rarely changing data | The same lookup on every request with no cache |

## Logging and telemetry

| Check | Where to look | Watch for |
|---|---|---|
| Log level | Logger config per environment | `debug` or `trace` in production |
| Payload logging | Middleware, error handlers | Full request or response bodies (also a privacy risk) |
| Retention | Log group or workspace settings | Never expires, or longer than any stated requirement |
| Metric cardinality | Metric labels and dimensions | User IDs, request IDs or URLs with IDs as labels |
| Tracing and sampling | Tracing config | 100% sampling in production with no NFR requiring it |
| Duplication | Log shipping | The same logs sent to two platforms |

## Sizing a saving

1. **Usage:** from billing data, metrics, the documents or the user. Otherwise TBD.
2. **Price:** from the provider's pricing page, pricing API or calculator, for the region, with the date.
3. **Saving:** current minus proposed, per month. Show the arithmetic.
4. **Confidence:** Confirmed (billing data), Estimated (price × usage from sources) or Directional (pattern only).

# Azure

## Official read-only tools (only with the user's go-ahead)

| Source | How | Gives |
|---|---|---|
| Azure MCP server / Azure Resource Manager MCP (cost and pricing toolsets) | If configured in the session | Cost queries, forecasts, retail pricing |
| Azure Advisor | `az advisor recommendation list --category Cost` | Rightsizing, idle resources, reservations and savings plans |
| Cost Management | `az costmanagement query` (extension) or the Cost Management API | Spend by service, resource group, tag |
| Consumption | `az consumption usage list` | Usage detail |
| Retail prices | Azure Retail Prices API (`https://prices.azure.com/api/retail/prices`) or the pricing calculator | Prices to cite (with date and region) |

Use the subscription the user names. Record each call.

## Mapping the checks

| Area | IaC to read | Common findings |
|---|---|---|
| Compute | `Microsoft.Web/serverfarms` (SKU, Premium plan always-ready and minimum instances), VM and VM scale set sizes, AKS node pools (min count, autoscaler), Container Apps (`minReplicas`) | Premium or Dedicated plan where Consumption or Flex fits the load; minimum replicas > 0 without a latency NFR; dev and test running 24/7 |
| Storage | Storage accounts (access tier, lifecycle management policy, redundancy), managed disks (SKU), SQL and Cosmos DB | No lifecycle rules to Cool/Cold/Archive; GRS or GZRS with no recovery NFR that needs it; Premium SSD with no performance NFR |
| Databases | Cosmos DB throughput (manual vs autoscale vs serverless), SQL DTU or vCore tier | Manual RU/s provisioned for peak around the clock; cross-partition queries driving RU cost |
| Data transfer | VNets, NAT Gateway, Private Endpoints, Front Door or CDN | Cross-region traffic between tiers; no CDN for static content |
| Telemetry | Log Analytics workspace (retention, daily cap, table plans), Application Insights (sampling), diagnostic settings | Debug or verbose levels in prod; sampling disabled; retention beyond requirements; the same diagnostics sent to several destinations; Basic or Auxiliary table plans not considered for verbose logs |

## Watch for NFR conflicts

- **Zone-redundant or geo-redundant** SKUs, and geo-replication: usually tied to availability, RPO or RTO NFRs.
- **Premium plans and always-ready instances:** may be there for cold-start latency or VNet integration.
- **Log retention:** may be a compliance or audit requirement.

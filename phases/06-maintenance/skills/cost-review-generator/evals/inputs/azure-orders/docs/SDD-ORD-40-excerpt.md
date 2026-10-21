# SDD-ORD-40 v1.0 (Approved) — excerpt

- Azure, region West Europe. Azure Functions (Python) for the Order API; Cosmos DB (NoSQL) container `orders`, partition key `/customerId`.
- **ADR-02:** Functions Premium plan with always-ready instances, to meet NFR-01 cold-start latency. Consumption plan rejected (cold starts up to 10 s measured in the spike).
- Telemetry: Application Insights + Log Analytics workspace `ord-logs`. Security audit logs go to the `SecurityAudit` table.
- Order export files (CSV, daily) are written to Blob Storage and downloaded by finance within a week.

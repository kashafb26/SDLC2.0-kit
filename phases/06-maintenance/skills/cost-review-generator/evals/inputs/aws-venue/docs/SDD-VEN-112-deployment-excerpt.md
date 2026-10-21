# SDD-VEN-112 v1.0 (Approved) — excerpt: §9 Deployment and §8 Cross-cutting

- Region eu-west-1, three Availability Zones. Environments: prod, staging.
- ECS Fargate service `booking-api` behind an ALB; PostgreSQL on RDS.
- **ADR-04:** RDS runs Multi-AZ to meet NFR-03 (99.9%) and NFR-04. Single-AZ was rejected.
- **ADR-06:** booking audit events are written to the `booking-audit` CloudWatch log group, kept 1 year (NFR-05).
- §8 Logging: structured JSON, level `info` in prod, `debug` allowed in staging only. Never log request bodies (they contain personal data).
- Payment status arrives by provider webhook (API-08); the client shows the result on the next page load.
- Venue photos are uploaded to S3 and served to browsers.

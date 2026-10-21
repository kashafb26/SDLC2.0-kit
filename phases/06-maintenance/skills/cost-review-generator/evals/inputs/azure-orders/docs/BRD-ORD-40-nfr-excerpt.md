# BRD-ORD-40 v1.1 (Approved) — excerpt: Non-Functional Requirements

| ID | Requirement | Target |
|---|---|---|
| NFR-01 | Order API latency | p95 < 800 ms, including cold starts (the checkout UI times out at 2 s) |
| NFR-02 | Load | ~40,000 orders per month; peaks of 15 orders/second during promotions, otherwise under 1/second |
| NFR-03 | Availability | 99.5% monthly |
| NFR-04 | Recovery | RPO 24 hours, RTO 8 hours; single-region recovery is acceptable |
| NFR-05 | Log retention | Security audit logs 1 year; application telemetry 30 days |

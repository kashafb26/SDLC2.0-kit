# BRD-ANL-9 v1.0 (Approved) — excerpt: Non-Functional Requirements

| ID | Requirement | Target |
|---|---|---|
| NFR-01 | Data residency | All customer event data stays in the EU |
| NFR-02 | Availability | Ingest API and its Cloud SQL database 99.95% monthly |
| NFR-03 | Dashboard freshness | Dashboard figures at most 1 hour old |
| NFR-04 | Volume | `events` table ~4 TB today, growing ~200 GB per month; dashboards only show the last 30 days |
| NFR-05 | Log retention | No stated requirement for application logs; ingest audit records kept 400 days in Cloud SQL |

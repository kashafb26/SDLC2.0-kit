# SDD-ANL-9 v1.0 (Approved) — excerpt

- Google Cloud, region europe-west1. Cloud Run service `ingest-api`; Cloud SQL for PostgreSQL (`ingest-db`); BigQuery dataset `analytics` (location EU).
- **ADR-03:** Cloud SQL runs with high availability (regional) to meet NFR-02. Zonal was rejected.
- Raw event files land in a Cloud Storage bucket and are loaded into BigQuery hourly.
- Load: ~80 requests/second steady during business hours, near zero overnight.

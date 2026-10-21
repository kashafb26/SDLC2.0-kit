# BRD-VEN-112 v1.0 (Approved) — excerpt: Non-Functional Requirements

| ID | Requirement | Target |
|---|---|---|
| NFR-01 | Performance | p95 API latency < 500 ms at peak load |
| NFR-02 | Load | Peak 25 requests/second; ~6,000 Bookings per month |
| NFR-03 | Availability | 99.9% monthly for the booking API and database |
| NFR-04 | Recovery | RPO 15 minutes, RTO 4 hours |
| NFR-05 | Audit retention | Booking audit events kept for 1 year; application logs have no stated retention requirement |
| NFR-06 | Uploads | Venue photos (≤ 5 MB each) are kept while the Venue is active |

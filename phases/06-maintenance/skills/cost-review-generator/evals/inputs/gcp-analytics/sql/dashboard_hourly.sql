-- Scheduled query: runs every hour (NFR-03)
SELECT *
FROM `analytics.events`
WHERE DATE(event_ts) >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY);

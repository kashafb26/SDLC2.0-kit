<?php
// Nightly landlord report. Runs from cron on the old reports box (reports01).
$db = new mysqli(getenv('LEGACY_DB_HOST'), getenv('LEGACY_DB_USER'), getenv('LEGACY_DB_PASS'), 'riverside');
$res = $db->query("SELECT landlord_ref, COUNT(*) AS open_jobs FROM maintenance_requests WHERE status <> 'closed' GROUP BY landlord_ref");
$out = fopen('/var/reports/landlords-' . date('Y-m-d') . '.csv', 'w');
while ($row = $res->fetch_assoc()) { fputcsv($out, $row); }
mail('landlord-reports@riverside-lettings.example', 'Nightly landlord report', 'Attached');

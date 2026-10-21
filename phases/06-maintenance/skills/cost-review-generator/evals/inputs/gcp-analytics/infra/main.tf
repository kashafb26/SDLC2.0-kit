resource "google_cloud_run_v2_service" "ingest" {
  name     = "ingest-api"
  location = "europe-west1"
  template {
    scaling { min_instance_count = 10 }
    containers {
      resources { cpu_idle = false, limits = { cpu = "4", memory = "8Gi" } }
      env { name = "LOG_LEVEL", value = "DEBUG" }
    }
  }
}

resource "google_sql_database_instance" "ingest_db" {
  name             = "ingest-db"
  region           = "europe-west1"
  settings {
    tier              = "db-custom-8-32768"
    availability_type = "REGIONAL"
  }
}

resource "google_storage_bucket" "raw_events" {
  name          = "anl-raw-events"
  location      = "EUROPE-WEST4"
  storage_class = "STANDARD"
  versioning { enabled = true }
  # no lifecycle_rule; raw files are only needed until loaded into BigQuery
}

resource "google_bigquery_table" "events" {
  dataset_id = "analytics"
  table_id   = "events"
  # no time_partitioning, no clustering
}

resource "google_logging_project_bucket_config" "default" {
  project        = var.project
  location       = "global"
  bucket_id      = "_Default"
  retention_days = 3650
}
# No log exclusions. Cloud Run request logs include the /healthz probe every 5 seconds.

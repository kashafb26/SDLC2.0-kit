provider "aws" { region = "eu-west-2" }

resource "aws_s3_bucket" "photos" { bucket = "riverside-repair-photos" }

resource "aws_db_instance" "main" {
  identifier        = "riverside-prod"
  engine            = "postgres"
  engine_version    = "13.11"
  instance_class    = "db.t3.medium"
  allocated_storage = 50
  username          = "riverside"
  password          = var.db_password
}

resource "aws_elasticache_cluster" "redis" {
  cluster_id      = "riverside-queue"
  engine          = "redis"
  node_type       = "cache.t3.micro"
  num_cache_nodes = 1
}

resource "aws_ecs_cluster" "main" { name = "riverside" }

variable "db_password" { sensitive = true }

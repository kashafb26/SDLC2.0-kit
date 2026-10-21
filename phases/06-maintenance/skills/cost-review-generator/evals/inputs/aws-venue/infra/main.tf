variable "env" {}
variable "api_cpu" {}
variable "api_memory" {}
variable "api_desired_count" {}
variable "db_instance_class" {}

resource "aws_nat_gateway" "per_az" {
  count         = 3
  allocation_id = aws_eip.nat[count.index].id
  subnet_id     = aws_subnet.public[count.index].id
}
# Private subnets route 0.0.0.0/0 via NAT. No VPC endpoints are defined; the API reads and writes S3 (photos) and DynamoDB (sessions).

resource "aws_db_instance" "booking" {
  identifier              = "booking-${var.env}"
  engine                  = "postgres"
  instance_class          = var.db_instance_class
  multi_az                = true
  allocated_storage       = 500
  storage_type            = "gp2"
  backup_retention_period = 35
}

resource "aws_ecs_service" "booking_api" {
  name          = "booking-api"
  desired_count = var.api_desired_count
  # task: cpu = var.api_cpu, memory = var.api_memory, runtime platform X86_64
}

resource "aws_s3_bucket" "photos" {
  bucket = "ven-photos-${var.env}"
}
resource "aws_s3_bucket_versioning" "photos" {
  bucket = aws_s3_bucket.photos.id
  versioning_configuration { status = "Enabled" }
}
# No lifecycle configuration. No CloudFront; browsers load photos directly from S3 via the API's redirect.

resource "aws_cloudwatch_log_group" "api" {
  name = "/ecs/booking-api-${var.env}"
  # retention_in_days not set
}
resource "aws_cloudwatch_log_group" "audit" {
  name              = "booking-audit"
  retention_in_days = 365
}

resource "aws_lambda_function" "thumbnail" {
  function_name = "photo-thumbnail-${var.env}"
  memory_size   = 10240
  timeout       = 900
  architectures = ["x86_64"]
}

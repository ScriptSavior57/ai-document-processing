# 環境設定
variable "environment" {
  description = "Environment name (local/develop/production)"
  type        = string
  default     = "local"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "app-project"
}

# AWS/LocalStack設定
variable "aws_region" {
  description = "AWS Region"
  type        = string
  default     = "us-east-1"
}

variable "localstack_endpoint" {
  description = "LocalStack endpoint URL"
  type        = string
  default     = "http://localhost:4566"
}

# Lambda設定
variable "lambda_zip_path" {
  description = "Path to the Lambda deployment package"
  type        = string
  default     = "../../deployment/dev/lambda/batch-listener.zip"
}

variable "lambda_function_name" {
  description = "Lambda function name"
  type        = string
  default     = "batch-listener"
}

variable "lambda_runtime" {
  description = "Lambda runtime"
  type        = string
  default     = "python3.9"
}

variable "lambda_timeout" {
  description = "Lambda timeout in seconds"
  type        = number
  default     = 60
}

variable "lambda_memory_size" {
  description = "Lambda memory size in MB"
  type        = number
  default     = 256
}

# MySQL設定（Lambda環境変数用）
variable "mysql_host" {
  description = "MySQL host"
  type        = string
  default     = "host.docker.internal"  # For Lambda in LocalStack to connect to MySQL in Docker
}

variable "mysql_port" {
  description = "MySQL port"
  type        = string
  default     = "3306"
}

variable "mysql_database" {
  description = "MySQL database name"
  type        = string
  default     = "app_project"
}

variable "mysql_user" {
  description = "MySQL user"
  type        = string
  default     = "user"
}

variable "mysql_password" {
  description = "MySQL password"
  type        = string
  default     = "password"
  sensitive   = true
}

# SQS設定
variable "sqs_queue_name" {
  description = "SQS queue name"
  type        = string
  default     = "batchSQS"
}

variable "sqs_visibility_timeout" {
  description = "SQS visibility timeout in seconds"
  type        = number
  default     = 300
}

variable "sqs_message_retention_seconds" {
  description = "SQS message retention period in seconds"
  type        = number
  default     = 1209600  # 14 days
}

# Step Functions設定
variable "step_function_name" {
  description = "Step Function state machine name"
  type        = string
  default     = "file-processing-pipeline"
}

# AWS Batch設定
variable "batch_compute_environment_name" {
  description = "Batch compute environment name"
  type        = string
  default     = "app-project-batch-compute"
}

variable "batch_job_queue_name" {
  description = "Batch job queue name"
  type        = string
  default     = "app-project-batch-queue"
}

variable "batch_job_definition_name" {
  description = "Batch job definition name"
  type        = string
  default     = "app-project-batch-job"
}

# S3設定
variable "s3_bucket_name" {
  description = "S3 bucket name for batch processing"
  type        = string
  default     = "app-project-batch-bucket"
} 
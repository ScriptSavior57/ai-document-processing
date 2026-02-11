# 環境設定
variable "environment" {
  description = "Environment name (local/develop/production)"
  type        = string
  default     = "develop"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "app-project"
}

# AWS設定
variable "aws_region" {
  description = "AWS Region"
  type        = string
  default     = "ap-northeast-1"  # 東京リージョン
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
  default     = "app-project-batch-listener-dev"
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

# MySQL設定（RDS or ECS内のMySQLを想定）
variable "mysql_host" {
  description = "MySQL host"
  type        = string
  # 実際のRDS/ECSのエンドポイントに置き換える
  default     = "your-rds-endpoint.ap-northeast-1.rds.amazonaws.com"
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
  default     = "admin"
}

variable "mysql_password" {
  description = "MySQL password"
  type        = string
  sensitive   = true
}

# SQS設定
variable "sqs_queue_name" {
  description = "SQS queue name"
  type        = string
  default     = "app-project-batchSQS-dev"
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
  default     = "app-project-file-processing-pipeline-dev"
}

# AWS Batch設定
variable "batch_compute_environment_name" {
  description = "Batch compute environment name"
  type        = string
  default     = "app-project-batch-compute-dev"
}

variable "batch_job_queue_name" {
  description = "Batch job queue name"
  type        = string
  default     = "app-project-batch-queue-dev"
}

variable "batch_job_definition_name" {
  description = "Batch job definition name"
  type        = string
  default     = "app-project-batch-job-dev"
}

# VPC設定（既存のVPCを使用する場合）
variable "vpc_id" {
  description = "VPC ID for Lambda and other resources"
  type        = string
}

variable "subnet_ids" {
  description = "Subnet IDs for Lambda and other resources"
  type        = list(string)
}

variable "security_group_ids" {
  description = "Security group IDs for Lambda"
  type        = list(string)
} 
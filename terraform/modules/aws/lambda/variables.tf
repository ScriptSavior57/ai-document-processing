variable "function_name" {
  description = "lambda function name"
  type        = string
  default     = "batch-listener"
}

variable "exclude_files" {
  description = "execlude file in zip"
  type        = list(string)
  default     = [""]
}

variable "timeout" {
  description = "lambda execution timeout second"
  type        = number
  default     = 60
}

variable "memory_size" {
  description = "lambda memory size"
  type        = number
  default     = 256
}

# from tfvars
variable "environment" {}

# from module.aws.iam
variable "lambda_role_arn" {}

# from module.aws.rds
variable "db_host" {}
variable "db_user" {}
variable "db_pass" {}
variable "db_name" {}


# from module.aws.vpc
variable "public_batch_subnet_ids" {}
variable "batch_sg_id" {}

# from module.aws.sqs
variable "sqs_main_queue_arn" {}
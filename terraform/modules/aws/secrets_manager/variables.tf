variable "db_endpoint" {
  type = string
}

variable "db_username" {
    type = string
}

variable "db_password" {
    type = string
}

variable "db_dbname" {
    type = string
}

variable "document_intelligence_endpoint" {
  type    = string
}

variable "document_intelligence_key" {
  type    = string
}


# from tfvars
variable "environment" {}
variable "region" {}
variable "jwt_hs256_secret_key" {}

# from module.aws.s3
variable "s3_pdf_files_bucket_name" {}
variable "s3_structured_data_bucket_name" {}

# from module.aws.iam
variable "ecs_backend_iam_user_key" {}

variable "step_function_arn" {}
variable "batch_job_queue" {}
variable "batch_job_definition" {}
variable "retry_config" {
  default = [
    {
      ErrorEquals     = ["States.TaskFailed"]
      IntervalSeconds = 60
      MaxAttempts     = 5
      BackoffRate     = 3
    }
  ]
}
variable "log_level" {
    default = "ALL"
}

variable "include_execution_data" {
    default = true
}

# value from tfvars
variable "batch_containers" {}

# value from module.aws.batch
variable "job_definition_arns" {}

# value from module.aws.iam
variable "step_functions_role_arn" {}

# value from module.aws.sqs
variable "sqs_main_queue_url" {}

# value from module.aws.lambda
variable "lambda_arn" {}
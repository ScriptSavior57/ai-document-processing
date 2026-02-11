variable "sqs_queue_name" {
  description = "Name of SQS queue"
  type        = string
  default     = "batch"
}

variable "sqs_visibility_timeout" {
  description = "value"
  type        = number
  default     = 900 # 15 minute
}

variable "sqs_message_retention_seconds" {
  description = "Number of seconds SQS retains a message"
  type        = number
  default     = 1209600 # 14 days
}

# from tfvars.main
variable "environment" {}

# value from tfvars
variable "environment" {}
variable "region" {}

# value from module.aws.secret_manager
variable "secrets_arns" {}

# value from module.aws.s3
variable "s3_bucket_names" {}

# value from module.aws.ecr
variable "cicd_target_repo" {}

# value from module.aws.ecs
variable "ecs_cluster_name" {}
variable "ecs_frontend_service_name" {}
variable "ecs_backend_service_name" {}

# value from module.aws.sqs
variable "sqs_queues_arns" {}
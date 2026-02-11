# value from tfvars
variable "region" {}
variable "batch_containers" {}

# value from module.aws.vpc
variable "subnet_ids" {}
variable "batch_sg" {}

# value from module.aws.iam
variable "instance_role_arn" {}
variable "instance_profile_name" {}
variable "service_role_arn" {}
variable "execution_role_arn" {}

# value from module.aws.ecr
variable "ecr_batch_repos" {}

# value from module.aws.s3
variable "s3_bucket_names" {}

variable "container_secrets_arn" {}
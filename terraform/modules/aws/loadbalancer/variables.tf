# value from tfvars
variable "environment" {}
variable "frontend_domain" {}
variable "backend_domain" {}

# value from module.aws.vpc
variable "vpc_id" {}
variable "alb_sg_ids" {}
variable "public_subnet_ids" {}

# value from module.aws.acm
variable "frontend_cert_arn" {}
variable "backend_cert_arn" {}
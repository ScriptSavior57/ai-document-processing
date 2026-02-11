variable "rds_instance_type" {
  type    = string
}

variable "db_name" {
  type = string
  default = "app_project"
}

variable "db_username" {
  type = string
  default = "app_user"
}

variable "is_rds_available_ha" {
  type = bool
}


# value from module.aws.vpc
variable "db_security_group_id" {}
variable "subnet_ids" {}

# value from tfvars
variable "environment" {}
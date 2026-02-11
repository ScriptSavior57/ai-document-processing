# value from tfvars
variable "domain_name" {}
variable "frontend_domain" {}
variable "backend_domain" {}

# value from module.aws.acm
variable "frontend_validation_options" {}
variable "backend_validation_options" {}

# value from module.aws.loadbalancer
variable "lb_dns_name" {}
variable "lb_zone_id" {}
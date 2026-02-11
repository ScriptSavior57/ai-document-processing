variable "aws_region"     { type = string }
variable "image_uri"      { type = string }   # complete ECR URI incl. tag
variable "cluster_name"   { type = string }
variable "service_name"   { type = string }
variable "subnet_ids"     { type = list(string) }
variable "security_group" { type = string }

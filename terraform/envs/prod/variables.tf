variable "region" {
  description = "The region to deploy resources"
  type        = string
}

variable "aws_profile" {
  description = "AWS CLI profile name to be used for deployment"
  type        = string
}

variable "environment" {
  description = "dev or prod"
  type        = string
}

variable "rds_instance_type" {
  description = "The RDS Database instance type"
  type        = string
}

variable "is_rds_available_ha" {
  description = "Enable or disable high availability for RDS"
  type        = bool
}

variable "domain_name" {
  description = "Domain name as a starting point for creating a zone in Route53"
  type        = string
}

variable "frontend_domain" {
  description = "Frontend domain"
  type        = string
}

variable "backend_domain" {
  description = "Backend domain"
  type        = string
}

variable "is_allow_global_access" {
  description = "Publish the Frontend and Backend associated with LB to 0.0.0.0.0/0"
  type        = string
}

################
# ECS Variable
################
# Frontend
variable "frontend_container_cpu" {
  description = "Maximum number of vCPUs allocated to ECS Fargate"
  type        = number
}

variable "frontend_container_memory" {
  description = "Maximum RAM capacity allocated to ECS Fargate"
  type        = number
}

variable "frontend_min_container_num" {
  description = "Minimum number of containers to launch with ECS Fargate"
  type        = string
}

variable "frontend_max_container_num" {
  description = "Maximum number of containers to launch with ECS Fargate"
  type        = string
}

variable "frontend_container_port" {
  description = "Port for the container"
  type        = number
}

# Backend
variable "backend_container_cpu" {
  description = "Maximum number of vCPUs allocated to ECS Fargate"
  type        = number
}

variable "backend_container_memory" {
  description = "Maximum RAM capacity allocated to ECS Fargate"
  type        = number
}

variable "backend_min_container_num" {
  description = "Minimum number of containers to launch with ECS Fargate"
  type        = string
}

variable "backend_max_container_num" {
  description = "Maximum number of containers to launch with ECS Fargate"
  type        = string
}

variable "backend_container_port" {
  description = "Port for the container"
  type        = number
}

variable "azure_subscription_id" {
  description = "Azure Subscription ID"
  type        = string
}

variable "azure_tenant_id" {
  description = "Azure Tenant ID"
  type        = string
}

variable "azure_sp_appid" {
  description = "AppID of the service principal in Azure"
  type        = string
}

variable "azure_sp_secret" {
  description = "Secret(password) of the service principal in Azure"
  type        = string
}

variable "batch_containers" {
  description = "Batch container name with ID and name"
  type = list(object({
    id         = number
    name       = string
    is_use_gpu = bool
    env        = string
  }))
}

variable "is_use_azure_ai_free_plan" {
  description = "Whether to use Document Intelligence in the free framework"
  type        = bool
}

variable "jwt_hs256_secret_key" {
  description = "HS256 secret key to be used in the backend"
  type        = string
}

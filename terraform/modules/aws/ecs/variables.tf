################
# ECS Task Definition
################
# Frontend
variable "frontend_container_cpu" {
  description = "CPU units for the container"
  type        = number
}

variable "frontend_container_memory" {
  description = "Memory units for the container"
  type        = number
}

variable "frontend_task_execution_role_arn" {
  description = "ARN of the task execution role"
  type        = string
}

variable "frontend_container_image" {
  description = "Docker image for the container"
  type        = string
}

variable "frontend_container_port" {
  description = "Port for the container"
  type        = number
}

# Backend
variable "backend_container_cpu" {
  description = "CPU units for the container"
  type        = number
}

variable "backend_container_memory" {
  description = "Memory units for the container"
  type        = number
}

variable "backend_task_execution_role_arn" {
  description = "ARN of the task execution role"
  type        = string
}

variable "backend_task_role_arn" {
  description = "ARN of the task role"
  type        = string
}

variable "backend_container_image" {
  description = "Docker image for the container"
  type        = string
}

variable "backend_container_port" {
  description = "Port for the container"
  type        = number
}

################
# ECS Service
################
# Frontend
variable "frontend_min_container_num" {
  description = "Minimum number of tasks"
  type        = number
}

variable "frontend_max_container_num" {
  description = "Max number of tasks"
  type        = number
}

variable "frontend_subnet_ids" {
  description = "IDs of the public subnets"
  type        = list(string)
}

variable "frontend_target_group_arn" {
  description = "ARN of the ALB target group"
  type        = string
}

# Backend
variable "backend_min_container_num" {
  description = "Minimum number of tasks"
  type        = number
}

variable "backend_max_container_num" {
  description = "Max number of tasks"
  type        = number
}

variable "backend_subnet_ids" {
  description = "IDs of the public subnets"
  type        = list(string)
}

variable "backend_target_group_arn" {
  description = "ARN of the ALB target group"
  type        = string
}


# General
variable "ecs_security_group" {
  description = "Security group ID for ECS tasks"
  type        = string
}


# value from tfvars
variable "region" {}
variable "environment" {}

# value from module.aws.secret_manager
variable "container_secrets_arn" {}
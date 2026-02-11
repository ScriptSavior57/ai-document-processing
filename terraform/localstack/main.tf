terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
  
  # LocalStack設定
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    lambda         = var.localstack_endpoint
    sqs            = var.localstack_endpoint
    s3             = var.localstack_endpoint
    stepfunctions  = var.localstack_endpoint
    batch          = var.localstack_endpoint
    iam            = var.localstack_endpoint
    logs           = var.localstack_endpoint
  }
}

# データソース: LocalStack用MySQL設定
locals {
  mysql_config = {
    host     = var.mysql_host
    port     = var.mysql_port
    database = var.mysql_database
    user     = var.mysql_user
    password = var.mysql_password
  }
  
  environment = var.environment
  project     = var.project_name
} 
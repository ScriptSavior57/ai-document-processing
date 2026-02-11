terraform {
  required_version = ">= 1.11.2"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "5.96.0"
    }
    azurerm = {
      source = "hashicorp/azurerm"
      version = "= 4.26.0"
    }
    docker = {
      source  = "kreuzwerker/docker"
      version = "= 3.0.2"
    }
  }
}

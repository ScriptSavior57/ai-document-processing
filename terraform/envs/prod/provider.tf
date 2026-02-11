provider "aws" {
  region  = var.region
  profile = var.aws_profile
}

provider "azurerm" {
  features {}
  subscription_id = var.azure_subscription_id
  client_id       = var.azure_sp_appid
  client_secret   = var.azure_sp_secret
  tenant_id       = var.azure_tenant_id
}


# 現在のAWSアカウントIDを取得
data "aws_caller_identity" "current" {}
# ECR認証情報を取得
data "aws_ecr_authorization_token" "token" {}

# artifact registry作成後にロード
provider "docker" {
  registry_auth {
    address  = "${data.aws_caller_identity.current.account_id}.dkr.ecr.${var.region}.amazonaws.com"
    username = data.aws_ecr_authorization_token.token.user_name
    password = data.aws_ecr_authorization_token.token.password
  }
}

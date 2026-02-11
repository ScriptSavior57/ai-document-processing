terraform {
  backend "s3" {
    region  = "ap-northeast-1"
    profile = "your-aws-profile-prod"  # TODO: Set with your AWS profile name
    bucket  = "your-terraform-state-bucket-prod"  # TODO: Set with your S3 bucket
    key     = "app-project-prod.tfstate"
  }
}

terraform {
  backend "s3" {
    region  = "ap-northeast-1"
    profile = "your-aws-profile-dev"  # TODO: Set with your AWS profile name
    bucket  = "your-terraform-state-bucket-dev"  # TODO: Set with your S3 bucket
    key     = "app-project-dev.tfstate"
  }
}

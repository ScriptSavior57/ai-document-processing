locals {
  backend_secret_manager_env = {
    "ACCESS_TOKEN_EXPIRE_MINUTES"    = "${var.container_secrets_arn}:ACCESS_TOKEN_EXPIRE_MINUTES::"
    "ALGORITHM"                      = "${var.container_secrets_arn}:ALGORITHM::"
    "AWS_ACCESS_KEY_ID"              = "${var.container_secrets_arn}:AWS_ACCESS_KEY_ID::"
    "AWS_S3_BUCKET_PDF_FILES"        = "${var.container_secrets_arn}:AWS_S3_BUCKET_PDF_FILES::"
    "AWS_S3_BUCKET_STRUCTURED_DATA"  = "${var.container_secrets_arn}:AWS_S3_BUCKET_STRUCTURED_DATA::"
    "AWS_BATCH5_JOBQUEUE"            = "${var.container_secrets_arn}:AWS_BATCH5_JOBQUEUE::"
    "AWS_BATCH5_JOBDEFINITION"       = "${var.container_secrets_arn}:AWS_BATCH5_JOBDEFINITION::"
    "AWS_STEP_FUNCTION_ARN"          = "${var.container_secrets_arn}:AWS_STEP_FUNCTION_ARN::"
    "AWS_SECRET_ACCESS_KEY"          = "${var.container_secrets_arn}:AWS_SECRET_ACCESS_KEY::"
    "DOCUMENT_INTELLIGENCE_ENDPOINT" = "${var.container_secrets_arn}:DOCUMENT_INTELLIGENCE_ENDPOINT::"
    "DOCUMENT_INTELLIGENCE_KEY"      = "${var.container_secrets_arn}:DOCUMENT_INTELLIGENCE_KEY::"
    "ENVIRONMENT"                    = "${var.container_secrets_arn}:ENVIRONMENT::"
    "MYSQL_DATABASE"                 = "${var.container_secrets_arn}:MYSQL_DATABASE::"
    "MYSQL_HOST"                     = "${var.container_secrets_arn}:MYSQL_HOST::"
    "MYSQL_PASSWORD"                 = "${var.container_secrets_arn}:MYSQL_PASSWORD::"
    "MYSQL_PORT"                     = "${var.container_secrets_arn}:MYSQL_PORT::"
    "MYSQL_USER"                     = "${var.container_secrets_arn}:MYSQL_USER::"
    "SECRET_KEY"                     = "${var.container_secrets_arn}:SECRET_KEY::"
  }
}

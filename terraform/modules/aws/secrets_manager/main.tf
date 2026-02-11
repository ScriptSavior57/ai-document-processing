resource "aws_secretsmanager_secret" "container_secrets" {
  name        = "container-secrets"
  description = "Secrets for the document processing application"

  # destroy後即削除
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "container_secrets" {
  secret_id = aws_secretsmanager_secret.container_secrets.id
  secret_string = jsonencode({
    MYSQL_HOST                     = var.db_endpoint
    MYSQL_USER                     = var.db_username
    MYSQL_PASSWORD                 = var.db_password
    MYSQL_DATABASE                 = var.db_dbname
    MYSQL_PORT                     = 3306
    DOCUMENT_INTELLIGENCE_ENDPOINT = var.document_intelligence_endpoint
    DOCUMENT_INTELLIGENCE_KEY      = var.document_intelligence_key
    AWS_S3_BUCKET_PDF_FILES        = var.s3_pdf_files_bucket_name
    AWS_S3_BUCKET_STRUCTURED_DATA  = var.s3_structured_data_bucket_name
    AWS_BATCH5_JOBQUEUE            = var.batch_job_queue
    AWS_BATCH5_JOBDEFINITION       = var.batch_job_definition
    AWS_STEP_FUNCTION_ARN          = var.step_function_arn
    SECRET_KEY                     = var.jwt_hs256_secret_key
    ALGORITHM                      = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES    = 21600
    AWS_REGION                     = var.region
    ENVIRONMENT                    = var.environment == "dev" ? "development" : (var.environment == "prod" ? "production" : var.environment)
    AWS_ACCESS_KEY_ID              = var.ecs_backend_iam_user_key.id
    AWS_SECRET_ACCESS_KEY          = var.ecs_backend_iam_user_key.secret
  })
}

locals {
  # EC2(GPU)/Fargate sorting
  gpu_compute_containers = {
    for container in var.batch_containers :
    container.name => container
    if container.is_use_gpu == true
  }
  nongpu_compute_comtainers = {
    for container in var.batch_containers :
    container.name => container
    if container.is_use_gpu == false
  }

  # Formatting for output
  gpu_job_definition_arn = {
    for name, job_def in aws_batch_job_definition.gpu_job :
    name => {
      "job_def_arn"   = job_def.arn,
      "job_queue_arn" = aws_batch_job_queue.gpu_job_queue.arn
    }
  }
  nongpu_job_definition_arn = {
    for name, job_def in aws_batch_job_definition.fargate_job :
    name => {
      "job_def_arn"   = job_def.arn
      "job_queue_arn" = aws_batch_job_queue.fargate_job_queue.arn
    }
  }

  # Batch Environment
  # Batch1~Batch4
  s3_accessable_env = {
    STORAGE_BACKEND        = "s3"
    AWS_REGION             = var.region
    S3_PDF_BUCKET          = var.s3_bucket_names[0]
    S3_INFER_RESULT_BUCKET = var.s3_bucket_names[1]
    S3_DATA_MODEL_BUCKET   = var.s3_bucket_names[2]
  }
  s3_secret_manager_env = {
    "DOCUMENT_INTELLIGENCE_ENDPOINT" = "${var.container_secrets_arn}:DOCUMENT_INTELLIGENCE_ENDPOINT::"
    "DOCUMENT_INTELLIGENCE_KEY"      = "${var.container_secrets_arn}:DOCUMENT_INTELLIGENCE_KEY::"
  }

  # Batch5
  rds_accessable_env = {}
  rds_secret_manager_env = {
    "ACCESS_TOKEN_EXPIRE_MINUTES"    = "${var.container_secrets_arn}:ACCESS_TOKEN_EXPIRE_MINUTES::"
    "ALGORITHM"                      = "${var.container_secrets_arn}:ALGORITHM::"
    "AWS_ACCESS_KEY_ID"              = "${var.container_secrets_arn}:AWS_ACCESS_KEY_ID::"
    "AWS_S3_BUCKET_PDF_FILES"        = "${var.container_secrets_arn}:AWS_S3_BUCKET_PDF_FILES::"
    "AWS_S3_BUCKET_STRUCTURED_DATA"  = "${var.container_secrets_arn}:AWS_S3_BUCKET_STRUCTURED_DATA::"
    "AWS_BATCH5_JOBQUEUE"            = "${var.container_secrets_arn}:AWS_BATCH5_JOBQUEUE::"
    "AWS_BATCH5_JOBDEFINITION"       = "${var.container_secrets_arn}:AWS_BATCH5_JOBDEFINITION::"
    "AWS_STEP_FUNCTION_ARN"          = "${var.container_secrets_arn}:AWS_STEP_FUNCTION_ARN::"
    "AWS_SECRET_ACCESS_KEY"          = "${var.container_secrets_arn}:AWS_SECRET_ACCESS_KEY::"
    # "DOCUMENT_INTELLIGENCE_ENDPOINT" = "${var.container_secrets_arn}:DOCUMENT_INTELLIGENCE_ENDPOINT::"
    # "DOCUMENT_INTELLIGENCE_KEY"      = "${var.container_secrets_arn}:DOCUMENT_INTELLIGENCE_KEY::"
    "ENVIRONMENT"                    = "${var.container_secrets_arn}:ENVIRONMENT::"
    "MYSQL_DATABASE"                 = "${var.container_secrets_arn}:MYSQL_DATABASE::"
    "MYSQL_HOST"                     = "${var.container_secrets_arn}:MYSQL_HOST::"
    "MYSQL_PASSWORD"                 = "${var.container_secrets_arn}:MYSQL_PASSWORD::"
    "MYSQL_PORT"                     = "${var.container_secrets_arn}:MYSQL_PORT::"
    "MYSQL_USER"                     = "${var.container_secrets_arn}:MYSQL_USER::"
    "SECRET_KEY"                     = "${var.container_secrets_arn}:SECRET_KEY::"
  }

}

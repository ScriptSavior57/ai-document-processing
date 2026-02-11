# Batch IAMロール
resource "aws_iam_role" "batch_service_role" {
  name = "${var.project_name}-batch-service-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "batch.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "${var.project_name}-batch-service-role"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# Batch実行ロール
resource "aws_iam_role" "batch_instance_role" {
  name = "${var.project_name}-batch-instance-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "${var.project_name}-batch-instance-role"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# Batch ジョブロール
resource "aws_iam_role" "batch_job_role" {
  name = "${var.project_name}-batch-job-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "batch.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "${var.project_name}-batch-job-role"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# Batch ジョブロールポリシー
resource "aws_iam_role_policy" "batch_job_policy" {
  name = "${var.project_name}-batch-job-policy"
  role = aws_iam_role.batch_job_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:ListBucket"
        ]
        Resource = [
          "arn:aws:s3:::${var.s3_bucket_pdf_files}",
          "arn:aws:s3:::${var.s3_bucket_pdf_files}/*",
          "arn:aws:s3:::${var.s3_bucket_structured_data}",
          "arn:aws:s3:::${var.s3_bucket_structured_data}/*"
        ]
      }
    ]
  })
}

# AWS Batch Compute Environment
resource "aws_batch_compute_environment" "main" {
  compute_environment_name = var.batch_compute_environment_name
  type                     = "UNMANAGED"  # LocalStackではUNMANAGEDを使用
  state                    = "ENABLED"
  
  tags = {
    Name        = "${var.project_name}-batch-compute"
    Environment = var.environment
  }
}

# AWS Batch Job Queue
resource "aws_batch_job_queue" "main" {
  name                 = var.batch_job_queue_name
  state                = "ENABLED"
  priority             = 1
  compute_environment_order {
    order               = 1
    compute_environment = aws_batch_compute_environment.main.arn
  }
  
  tags = {
    Name        = "${var.project_name}-batch-queue"
    Environment = var.environment
  }
}

# 1. Test Batch Job Definition (プロジェクト一覧)
resource "aws_batch_job_definition" "test_batch" {
  name = "${var.project_name}-test-batch-job"
  type = "container"
  
  container_properties = jsonencode({
    image      = "${var.project_name}-batch:test"
    vcpus      = 1
    memory     = 512
    jobRoleArn = aws_iam_role.batch_job_role.arn
    
    environment = [
      { name = "MYSQL_HOST", value = var.mysql_host },
      { name = "MYSQL_PORT", value = var.mysql_port },
      { name = "MYSQL_USER", value = var.mysql_user },
      { name = "MYSQL_PASSWORD", value = var.mysql_password },
      { name = "DB_NAME", value = var.mysql_database },
      { name = "MYSQL_DATABASE", value = var.mysql_database }
    ]
    
    command = ["python", "batch/job.py", "project"]
  })
  
  tags = {
    Name        = "${var.project_name}-test-batch"
    Environment = var.environment
    Type        = "test"
  }
}

# 2. Upload Batch Job Definition (scriptA系)
resource "aws_batch_job_definition" "upload_batch" {
  name = "${var.project_name}-upload-batch-job"
  type = "container"
  
  container_properties = jsonencode({
    image      = "${var.project_name}-batch:upload"
    vcpus      = 2
    memory     = 1024
    jobRoleArn = aws_iam_role.batch_job_role.arn
    
    environment = [
      { name = "AWS_S3_BUCKET_PDF_FILES", value = var.s3_bucket_pdf_files },
      { name = "AWS_S3_BUCKET_STRUCTURED_DATA", value = var.s3_bucket_structured_data },
      { name = "AWS_DEFAULT_REGION", value = var.aws_region },
      { name = "AWS_ENDPOINT_URL", value = var.localstack_endpoint }
    ]
    
    command = ["python", "batch/job.py", "upload-all"]
  })
  
  tags = {
    Name        = "${var.project_name}-upload-batch"
    Environment = var.environment
    Type        = "upload"
  }
}

# 3. Batch5 Job Definition (DB移行)
resource "aws_batch_job_definition" "batch5" {
  name = "${var.project_name}-batch5-job"
  type = "container"
  
  container_properties = jsonencode({
    image      = "${var.project_name}-batch:batch5"
    vcpus      = 2
    memory     = 2048
    jobRoleArn = aws_iam_role.batch_job_role.arn
    
    environment = [
      { name = "MYSQL_HOST", value = var.mysql_host },
      { name = "MYSQL_PORT", value = var.mysql_port },
      { name = "MYSQL_USER", value = var.mysql_user },
      { name = "MYSQL_PASSWORD", value = var.mysql_password },
      { name = "DB_NAME", value = var.mysql_database },
      { name = "MYSQL_DATABASE", value = var.mysql_database },
      { name = "AWS_S3_BUCKET_PDF_FILES", value = var.s3_bucket_pdf_files },
      { name = "AWS_S3_BUCKET_STRUCTURED_DATA", value = var.s3_bucket_structured_data },
      { name = "AWS_DEFAULT_REGION", value = var.aws_region },
      { name = "AWS_ENDPOINT_URL", value = var.localstack_endpoint }
    ]
    
    command = ["python", "batch/job.py", "batch5"]
    
    # Parameters will be passed dynamically by Step Functions
    parameters = {
      project_id = "Ref::project_id"
      generation_id = "Ref::generation_id"
    }
  })
  
  tags = {
    Name        = "${var.project_name}-batch5"
    Environment = var.environment
    Type        = "batch5"
  }
}

# Output values
output "batch_compute_environment_arn" {
  value = aws_batch_compute_environment.main.arn
}

output "batch_job_queue_arn" {
  value = aws_batch_job_queue.main.arn
}

output "test_batch_job_definition_arn" {
  value = aws_batch_job_definition.test_batch.arn
}

output "upload_batch_job_definition_arn" {
  value = aws_batch_job_definition.upload_batch.arn
}

output "batch5_job_definition_arn" {
  value = aws_batch_job_definition.batch5.arn
} 
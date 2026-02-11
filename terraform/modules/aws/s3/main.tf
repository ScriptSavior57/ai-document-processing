# S3 Buckets for PDF storage, Inference results, and Model JSONs
resource "aws_s3_bucket" "pdf_files" {
  bucket = "${var.environment}-${var.pdf_bucket_name}"

  tags = {
    Name        = "app-project-pdf-files"
    Environment = var.environment
  }
}


resource "aws_s3_bucket" "inference_results" {
  bucket = "${var.environment}-${var.inference_result_jsons_bucket_name}"

  tags = {
    Name        = "app-project-inference-results"
    Environment = var.environment
  }
}

resource "aws_s3_bucket" "model_jsons" {
  bucket = "${var.environment}-${var.extracted_models_jsons_bucket_name}"

  tags = {
    Name        = "app-project-model-jsons"
    Environment = var.environment
  }
}

# Bucket encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "pdf_files" {
  bucket = aws_s3_bucket.pdf_files.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "inference_results" {
  bucket = aws_s3_bucket.inference_results.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "model_jsons" {
  bucket = aws_s3_bucket.model_jsons.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Get current AWS account ID
data "aws_caller_identity" "current" {}

# Pythonソースコードをzipに圧縮
# ビルド済みzipを利用するのでコメントアウト
#data "archive_file" "lambda_zip" {
#  type        = "zip"
#  source_dir  = "${path.module}/src_${var.function_name}"
#  output_path = "${path.module}/build_${var.function_name}/${var.function_name}.zip"
#  excludes    = var.exclude_files
#}

# Lambda関数
resource "aws_lambda_function" "main" {
  filename                       = local.lambda_zip_filepath
  function_name                  = var.function_name
  role                           = var.lambda_role_arn
  handler                        = "${var.function_name}.lambda_handler"
  runtime                        = "python3.9"
  timeout                        = var.timeout
  memory_size                    = var.memory_size
  reserved_concurrent_executions = -1


  #source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  vpc_config {
    subnet_ids         = var.public_batch_subnet_ids
    security_group_ids = [var.batch_sg_id]
  }

  environment {
    variables = local.lambda_env
  }

  tags = {
    Name        = var.function_name
    Environment = var.environment
  }
}

resource "aws_lambda_event_source_mapping" "lambda_sqs_trigger" {
  event_source_arn = var.sqs_main_queue_arn
  function_name    = aws_lambda_function.main.arn
  batch_size       = 10
}

# CloudWatch Log Group
resource "aws_cloudwatch_log_group" "lambda_logs" {
  name              = "/aws/lambda/${var.function_name}"
  retention_in_days = 30

  tags = {
    Name        = "${var.function_name}-logs"
    Environment = var.environment
  }
}

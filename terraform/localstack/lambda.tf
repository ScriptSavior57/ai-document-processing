# IAMロール
resource "aws_iam_role" "batch_listener_lambda_role" {
  name = "${var.lambda_function_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "${var.lambda_function_name}-role"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# 基本実行ポリシー
resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
  role       = aws_iam_role.batch_listener_lambda_role.name
}

# SQSアクセスポリシー
resource "aws_iam_role_policy" "lambda_sqs_policy" {
  name = "${var.lambda_function_name}-sqs-policy"
  role = aws_iam_role.batch_listener_lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]
        Resource = aws_sqs_queue.batch_sqs.arn
      }
    ]
  })
}

# Lambda関数
resource "aws_lambda_function" "batch_listener" {
  filename         = var.lambda_zip_path
  function_name    = var.lambda_function_name
  role            = aws_iam_role.batch_listener_lambda_role.arn
  handler         = "${var.lambda_function_name}.lambda_handler"
  source_code_hash = filebase64sha256(var.lambda_zip_path)
  runtime         = var.lambda_runtime
  timeout         = var.lambda_timeout
  memory_size     = var.lambda_memory_size

  environment {
    variables = {
      MYSQL_HOST     = local.mysql_config.host
      MYSQL_USER     = local.mysql_config.user
      MYSQL_PASSWORD = local.mysql_config.password
      DB_NAME        = local.mysql_config.database
      MYSQL_PORT     = local.mysql_config.port
    }
  }

  tags = {
    Name        = var.lambda_function_name
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# SQSトリガー設定
resource "aws_lambda_event_source_mapping" "sqs_trigger" {
  event_source_arn = aws_sqs_queue.batch_sqs.arn
  function_name    = aws_lambda_function.batch_listener.arn
  batch_size       = 10
  enabled          = true
}

# CloudWatch Logs
resource "aws_cloudwatch_log_group" "batch_listener_logs" {
  name              = "/aws/lambda/${var.lambda_function_name}"
  retention_in_days = local.environment == "local" ? 7 : 30

  tags = {
    Name        = "${var.lambda_function_name}-logs"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
} 
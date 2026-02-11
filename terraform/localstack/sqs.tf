# SQSキュー
resource "aws_sqs_queue" "batch_sqs" {
  name                       = var.sqs_queue_name
  delay_seconds              = 0
  max_message_size           = 262144  # 256 KB
  message_retention_seconds  = var.sqs_message_retention_seconds
  receive_wait_time_seconds  = 0
  visibility_timeout_seconds = var.sqs_visibility_timeout

  tags = {
    Name        = var.sqs_queue_name
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# Dead Letter Queue
resource "aws_sqs_queue" "batch_sqs_dlq" {
  name                      = "${var.sqs_queue_name}-dlq"
  message_retention_seconds = var.sqs_message_retention_seconds
  
  tags = {
    Name        = "${var.sqs_queue_name}-dlq"
    Environment = local.environment
    Project     = local.project
    ManagedBy   = "terraform"
  }
}

# DLQ ポリシー設定
resource "aws_sqs_queue_redrive_policy" "batch_sqs_redrive" {
  queue_url = aws_sqs_queue.batch_sqs.id
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.batch_sqs_dlq.arn
    maxReceiveCount     = 3
  })
}

# SQSアクセスポリシー
resource "aws_sqs_queue_policy" "batch_sqs_policy" {
  queue_url = aws_sqs_queue.batch_sqs.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]
        Resource = aws_sqs_queue.batch_sqs.arn
      },
      {
        Effect = "Allow"
        Principal = {
          Service = "states.amazonaws.com"
        }
        Action = "sqs:SendMessage"
        Resource = aws_sqs_queue.batch_sqs.arn
      }
    ]
  })
} 
# SQS Queue
resource "aws_sqs_queue" "batch_sqs" {
  name                       = "${var.sqs_queue_name}-queue"
  delay_seconds              = 0
  max_message_size           = 262144 # 256 KB
  message_retention_seconds  = var.sqs_message_retention_seconds
  receive_wait_time_seconds  = 0
  visibility_timeout_seconds = var.sqs_visibility_timeout

  tags = {
    Name        = "${var.sqs_queue_name}-queue"
    Type        = "MainQueue"
    environment = var.environment
  }
}

# Dead Letter Queue
resource "aws_sqs_queue" "batch_sqs_dlq" {
  name                      = "${var.sqs_queue_name}-dlq"
  message_retention_seconds = var.sqs_message_retention_seconds

  tags = {
    Name        = "${var.sqs_queue_name}-dlq"
    Type        = "DeadLetterQueue"
    environment = var.environment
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

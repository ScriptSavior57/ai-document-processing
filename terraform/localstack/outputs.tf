# SQS関連
output "sqs_queue_url" {
  value       = aws_sqs_queue.batch_sqs.url
  description = "The URL of the batch SQS queue"
}

output "sqs_queue_arn" {
  value       = aws_sqs_queue.batch_sqs.arn
  description = "The ARN of the batch SQS queue"
}

output "sqs_dlq_url" {
  value       = aws_sqs_queue.batch_sqs_dlq.url
  description = "The URL of the batch SQS DLQ"
}

# Lambda関連
output "lambda_function_name" {
  value       = aws_lambda_function.batch_listener.function_name
  description = "The name of the Lambda function"
}

output "lambda_function_arn" {
  value       = aws_lambda_function.batch_listener.arn
  description = "The ARN of the Lambda function"
}

# Step Functions関連
output "step_function_batch5_arn" {
  value       = aws_sfn_state_machine.batch5_pipeline.arn
  description = "The ARN of the Batch5 Step Functions state machine"
}

output "step_function_batch5_name" {
  value       = aws_sfn_state_machine.batch5_pipeline.name
  description = "The name of the Batch5 Step Functions state machine"
}

# LocalStack endpoint
output "localstack_endpoint" {
  value       = var.localstack_endpoint
  description = "LocalStack endpoint URL"
} 
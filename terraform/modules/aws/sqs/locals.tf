locals {
  sqs_queues_arns = [
    aws_sqs_queue.batch_sqs.arn,
    aws_sqs_queue.batch_sqs_dlq.arn
  ]
}
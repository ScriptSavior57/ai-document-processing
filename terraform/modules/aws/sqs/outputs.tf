output "sqs_queues_arns" {
    value = local.sqs_queues_arns
}

output "sqs_main_queue_arn" {
    value = aws_sqs_queue.batch_sqs.arn
}

output "sqs_main_queue_url" {
    value = aws_sqs_queue.batch_sqs.url
}
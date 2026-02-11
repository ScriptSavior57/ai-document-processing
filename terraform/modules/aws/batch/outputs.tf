output "job_definition_arns" {
  value = merge(local.gpu_job_definition_arn, local.nongpu_job_definition_arn)
}

output "batch5_jobdefinition" {
  value = aws_batch_job_definition.fargate_job["db-importer"].arn
}

output "batch5_jobqueue" {
  value = aws_batch_job_queue.fargate_job_queue.arn
}

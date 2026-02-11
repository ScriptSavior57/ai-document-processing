output "service_role_arn" {
  description = "ARN of the Batch service role"
  value       = aws_iam_role.batch_service.arn
}

output "instance_profile_arn" {
  description = "ARN of the EC2 instance profile"
  value       = aws_iam_instance_profile.batch_ec2_instance.arn
}

output "instance_profile_name" {
  description = "Name of the EC2 instance profile"
  value       = aws_iam_instance_profile.batch_ec2_instance.name
}

output "execution_role_arn" {
  description = "ARN of the ECS execution role"
  value       = aws_iam_role.ecs_execution.arn
}

output "stepfunctions_role_arn" {
  description = "ARN of the Step function execution role"
  value       = aws_iam_role.step_functions_role.arn
}

output "lambda_role_arn" {
  description = "ARN of the lambda execution role"
  value       = aws_iam_role.lambda_role.arn
}

output "ecs_backend_iam_user_key" {
  description = "IAM user access key information for the ECS backend"
  value = aws_iam_access_key.ecs_backend_user_key
}
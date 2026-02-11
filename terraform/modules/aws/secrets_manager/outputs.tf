output "secrets_arns" {
    value = [aws_secretsmanager_secret.container_secrets.arn]
}

output "container_secrets_arn" {
    value = aws_secretsmanager_secret.container_secrets.arn
}
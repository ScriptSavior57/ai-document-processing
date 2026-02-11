output "endpoint" {
    value = aws_db_instance.api_db.address
}

output "username" {
    value = aws_db_instance.api_db.username
}

output "password" {
    value = random_password.db_user_password.result
}

output "db_name" {
    value = aws_db_instance.api_db.db_name
}
locals {
  lambda_zip_filepath = "${path.module}/build_${var.function_name}/${var.function_name}.zip"

  lambda_env = {
    "MYSQL_HOST"     = var.db_host,
    "MYSQL_USER"     = var.db_user,
    "MYSQL_PASSWORD" = var.db_pass,
    "DB_NAME"        = var.db_name
    "MYSQL_PORT"     = "3306"
  }
}

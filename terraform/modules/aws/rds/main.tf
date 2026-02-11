# RDSユーザーのパスワードを生成
resource "random_password" "db_user_password" {
  length  = 16
  special = true
}

# RDS MySQL database
resource "aws_db_instance" "api_db" {
  identifier             = "api-db"
  engine                 = "mysql"
  engine_version         = "8.0"
  instance_class         = var.rds_instance_type
  allocated_storage      = 20
  storage_type           = "gp2"
  storage_encrypted      = true
  db_name                = var.db_name
  username               = var.db_username
  password               = random_password.db_user_password.result
  parameter_group_name   = "default.mysql8.0"
  vpc_security_group_ids = [var.db_security_group_id]
  db_subnet_group_name   = aws_db_subnet_group.main.name
  multi_az               = var.is_rds_available_ha == true ? true : false
  skip_final_snapshot    = true

  tags = {
    Name        = "app-project-mysql-rds"
    Environment = var.environment
  }
}

# DB subnet group
resource "aws_db_subnet_group" "main" {
  name       = "db-subnet-group"
  subnet_ids = var.subnet_ids

  tags = {
    Name        = "app-project-rds-sg"
    Environment = var.environment
  }
}
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name        = "app-project-vpc"
    Environment = var.environment
  }
}

# Public Subnet
# 10.0.0.0/24, 10.0.1.0/24
resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.${count.index}.0/24"
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true

  tags = {
    Name        = "app-project-subnet-public-${count.index + 1}"
    Environment = var.environment
    Type        = "Public"
  }
}

# Public Subnet for AWS Batch
# バッチ処理が大量に滞留しても問題ないように1024個のIPアドレスを持つサブネットを2つ作成
# 10.0.20.0/22, 10.0.24.0/22
resource "aws_subnet" "public_batch" {
  count                   = 2
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.${(count.index * 4) + 20}.0/22"
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = false

  tags = {
    Name        = "app-project-subnet-public-batch-${count.index + 1}"
    Environment = var.environment
    Type        = "Public"
  }
}

# Private Subnet
# 10.0.100.0/24, 10.0.101.0/24
resource "aws_subnet" "private" {
  count             = 2
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.${count.index + 100}.0/24"
  availability_zone = data.aws_availability_zones.available.names[count.index]

  tags = {
    Name        = "app-project-subnet-private-${count.index + 1}"
    Environment = var.environment
    Type        = "Private"
  }
}

# Internet gateway for public subnets
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name        = "app-project-igw"
    Environment = var.environment
  }
}

# Route tables and routes
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name        = "app-project-public-rt"
    Environment = var.environment
  }
}

resource "aws_route_table" "public_batch" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name        = "app-project-public-batch-rt"
    Environment = var.environment
  }
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = aws_vpc.main.cidr_block
    gateway_id = "local"
  }

  tags = {
    Name        = "app-project-private-rt"
    Environment = var.environment
  }
}

# Associate route tables with subnets
resource "aws_route_table_association" "public" {
  count          = length(aws_subnet.public)
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "public_batch" {
  count          = length(aws_subnet.public_batch)
  subnet_id      = aws_subnet.public_batch[count.index].id
  route_table_id = aws_route_table.public_batch.id
}

resource "aws_route_table_association" "private" {
  count          = length(aws_subnet.private)
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private.id
}

# Security groups
resource "aws_security_group" "alb_global_sg" {
  name        = "alb-global-sg"
  description = "[WARN] Global accessable security group for application loadbalancer"
  vpc_id      = aws_vpc.main.id

  # Allow HTTPS from anywhere
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow HTTP from anywhere (for redirects)
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name        = "app-project-alb-sg"
    Environment = var.environment
  }
}

resource "aws_security_group" "alb_customer_sg" {
  name        = "alb-customer-sg"
  description = "Customers ecurity group for application loadbalancer"
  vpc_id      = aws_vpc.main.id

  # Allow HTTPS from anywhere
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = var.customer_ip_addresses
  }

  # Allow HTTP from anywhere (for redirects)
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = var.customer_ip_addresses
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name        = "app-project-customer-sg"
    Environment = var.environment
  }
}

resource "aws_security_group" "alb_developper_sg" {
  name        = "alb-developper-sg"
  description = "Developpers security group for application loadbalancer"
  vpc_id      = aws_vpc.main.id

  # Allow HTTPS from anywhere
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = var.developper_ip_addresses
  }

  # Allow HTTP from anywhere (for redirects)
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = var.developper_ip_addresses
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name        = "app-project-customer-sg"
    Environment = var.environment
  }
}

resource "aws_security_group" "ecs_tasks" {
  name_prefix = "ECS-sg"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "Allow traffic from ALB"
    from_port       = 0
    to_port         = 0
    protocol        = "-1"
    security_groups = local.lb_security_groups
  }

  egress {
    description = "All outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name        = "app-project-ecs-sg"
    Environment = var.environment
  }
}

resource "aws_security_group" "batch" {
  name_prefix = "Batch-sg"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["10.0.0.0/8"]
  }

  egress {
    description = "All outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name        = "app-project-batch-sg"
    Environment = var.environment
  }
}


resource "aws_security_group" "rds" {
  name        = "rds-sg"
  description = "Security group for RDS MySQL database"
  vpc_id      = aws_vpc.main.id

  # Allow MySQL from API SG
  ingress {
    from_port = 3306
    to_port   = 3306
    protocol  = "tcp"
    security_groups = [
      aws_security_group.ecs_tasks.id,
      aws_security_group.batch.id
    ]
  }

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name        = "app-project-rds-sg"
    Environment = var.environment
  }
}

# Data source to get availability zones
data "aws_availability_zones" "available" {}

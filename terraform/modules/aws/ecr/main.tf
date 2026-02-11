################
# Frontend Repository
################
resource "aws_ecr_repository" "frontend_repository" {
  name                 = "frontend"
  image_tag_mutability = "MUTABLE"
  force_delete = true

  image_scanning_configuration {
    scan_on_push = true
  }
}

################
# Backend Repository
################
resource "aws_ecr_repository" "backend_repository" {
  name                 = "backend"
  image_tag_mutability = "MUTABLE"
  force_delete = true

  image_scanning_configuration {
    scan_on_push = true
  }
}

################
# Batch Repositories
################
resource "aws_ecr_repository" "batch_repositories" {
  for_each = { for c in var.batch_containers : c.name => c }

  name                 = "${each.value.name}"
  image_tag_mutability = "MUTABLE"
  force_delete = true

  image_scanning_configuration {
    scan_on_push = false
  }
}

# Repository policy
resource "aws_ecr_repository_policy" "batch_repository_policy" {
  for_each = aws_ecr_repository.batch_repositories

  repository = each.value.name
  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Sid    = "AllowPull",
        Effect = "Allow",
        Principal = {
          Service = "batch.amazonaws.com"
        },
        Action = [
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchGetImage",
          "ecr:BatchCheckLayerAvailability"
        ]
      }
    ]
  })
}

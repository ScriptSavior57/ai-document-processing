################
# Batch Service Role
################
resource "aws_iam_role" "batch_service" {
  name = "batch-service-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "batch.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "batch-service-role"
    Environment = var.environment
  }
}

resource "aws_iam_role_policy_attachment" "batch_service" {
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSBatchServiceRole"
  role       = aws_iam_role.batch_service.name
}

################
# EC2 Instance Role (Batch - GPU)
################
resource "aws_iam_role" "batch_ec2_instance" {
  name = "ec2-instance-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "batch-ec2-instance-role"
    Environment = var.environment
  }
}

resource "aws_iam_role_policy_attachment" "ec2_instance_container" {
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonEC2ContainerServiceforEC2Role"
  role       = aws_iam_role.batch_ec2_instance.name
}

resource "aws_iam_instance_profile" "batch_ec2_instance" {
  name = "batch-ec2-instance-profile"
  role = aws_iam_role.batch_ec2_instance.name

  tags = {
    Name        = "batch-ec2-instance-profile"
    Environment = var.environment
  }
}

################
# ECS Execution Role (for Fargate)
################
data "aws_caller_identity" "current" {}

resource "aws_iam_role" "ecs_execution" {
  name = "ecs-execution-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "ecs-execution-role"
    Environment = var.environment
  }
}

resource "aws_iam_role_policy_attachment" "ecs_execution" {
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
  role       = aws_iam_role.ecs_execution.name
}

# Additional policy for CloudWatch Logs and ECR access
resource "aws_iam_role_policy" "ecs_execution" {
  name = "ecs-execution-additional"
  role = aws_iam_role.ecs_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:CreateLogGroup"
        ]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogStreams",
          "logs:DescribeLogGroups"
        ]
        Resource = [
          "arn:aws:logs:${var.region}:${data.aws_caller_identity.current.account_id}:log-group:/ecs/*",
          "arn:aws:logs:${var.region}:${data.aws_caller_identity.current.account_id}:log-group:/ecs/*:*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "ecr:BatchCheckLayerAvailability",
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchGetImage"
        ]
        Resource = "*"
      }
    ]
  })
}

# S3 Access Policy for EC2 Instance Role
resource "aws_iam_role_policy" "allow_bucket_s3_access" {
  name = "allow-bucket-access"
  role = aws_iam_role.batch_ec2_instance.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:ListBucket",
          "s3:GetBucketLocation"
        ]
        Resource = [
          for bucket in var.s3_bucket_names : "arn:aws:s3:::${bucket}"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:GetObjectVersion",
          "s3:DeleteObjectVersion"
        ]
        Resource = [
          for bucket in var.s3_bucket_names : "arn:aws:s3:::${bucket}/*"
        ]
      }
    ]
  })
}

# S3 Access Policy for ECS Execution Role (Fargate)
resource "aws_iam_role_policy" "ecs_s3_access" {
  name = "ecs-s3-access"
  role = aws_iam_role.ecs_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:ListBucket",
          "s3:GetBucketLocation"
        ]
        Resource = [
          for bucket in var.s3_bucket_names : "arn:aws:s3:::${bucket}"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:GetObjectVersion",
          "s3:DeleteObjectVersion"
        ]
        Resource = [
          for bucket in var.s3_bucket_names : "arn:aws:s3:::${bucket}/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "ecs_secrets_manager_access" {
  name = "ecs-secretmanager-access"
  role = aws_iam_role.ecs_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue"
        ]
        Resource = var.secrets_arns
      }
    ]
  })
}

resource "aws_iam_role_policy" "ecs_stepfunctions_access" {
  name = "ecs-stepfunctions-access"
  role = aws_iam_role.ecs_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "states:StartExecution",
          "states:DescribeExecution"
        ]
        Resource = ["arn:aws:states:*:*:stateMachine:*"]
      }
    ]
  })
}

################
# ECS Backend IAM User
################
resource "aws_iam_user" "ecs_backend_iam_user" {
  name          = "${var.environment}-ecs-backend-user"
  path          = "/"
  force_destroy = true

  tags = {
    Name = "${var.environment}-ecs-backend-user"
  }
}

resource "aws_iam_policy" "ecs_backend_user_policy" {
  name        = "ecs-backend-user-policy"
  description = "Policy for pushing images to specific ECR repository"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      # バケットのリストアップ
      {
        Effect = "Allow"
        Action = [
          "s3:ListBucket",
          "s3:GetBucketLocation"
        ]
        Resource = [
          for bucket in var.s3_bucket_names : "arn:aws:s3:::${bucket}"
        ]
      },
      # バケットの読み書き
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:GetObjectVersion",
          "s3:DeleteObjectVersion"
        ]
        Resource = [
          for bucket in var.s3_bucket_names : "arn:aws:s3:::${bucket}/*"
        ]
      },
      # Stepfunctionsの起動権限
      {
        Effect = "Allow"
        Action = [
          "states:StartExecution",
          "states:DescribeExecution"
        ]
        Resource = ["arn:aws:states:*:*:stateMachine:*"]
      }
    ]
  })
}

# IAMロールにポリシーをアタッチ
resource "aws_iam_user_policy_attachment" "ecs_backend_user_policy_attachment" {
  user       = aws_iam_user.ecs_backend_iam_user.name
  policy_arn = aws_iam_policy.ecs_backend_user_policy.arn
}

# IAMアクセスキー/シークレットキーの生成
resource "aws_iam_access_key" "ecs_backend_user_key" {
  user = aws_iam_user.ecs_backend_iam_user.name
}

################
# For Step Functions
################
resource "aws_iam_role" "step_functions_role" {
  name = "stepfunctions-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "states.amazonaws.com"
        }
      }
    ]
  })
}

# Step Functions用のIAMポリシー
resource "aws_iam_policy" "step_functions_policy" {
  name = "stepfunctions-policy"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "batch:SubmitJob",
          "batch:DescribeJobs",
          "batch:TerminateJob"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:CreateLogDelivery",
          "logs:GetLogDelivery",
          "logs:UpdateLogDelivery",
          "logs:DeleteLogDelivery",
          "logs:ListLogDeliveries",
          "logs:PutResourcePolicy",
          "logs:DescribeResourcePolicies",
          "logs:DescribeLogGroups"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "events:PutTargets",
          "events:PutRule",
          "events:DescribeRule"
        ]
        Resource = "*"
      },
      {
        "Effect" : "Allow",
        "Action" : [
          "lambda:InvokeFunction"
        ],
        "Resource" : [
          "arn:aws:lambda:*:*:function:*"
        ]
      }
    ]
  })
}

# IAMロールにポリシーをアタッチ
resource "aws_iam_role_policy_attachment" "step_functions_policy_attachment" {
  role       = aws_iam_role.step_functions_role.name
  policy_arn = aws_iam_policy.step_functions_policy.arn
}

resource "aws_iam_role_policy_attachment" "step_functions_sqs_policy_attachment" {
  role       = aws_iam_role.step_functions_role.name
  policy_arn = aws_iam_policy.sqs_accessable_policy.arn
}


################
# For CI/CD User (ECR push)
################
resource "aws_iam_user" "ecr_push_user" {
  name          = "${var.environment}-cicd-user"
  path          = "/"
  force_destroy = true

  tags = {
    Name = "${var.environment}-cicd-user"
  }
}

resource "aws_iam_policy" "ecr_push_user_policy" {
  name        = "cicd-user-ecr-push-user-policy"
  description = "Policy for pushing images to specific ECR repository"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      # ECRログインパスワード情報取得
      {
        Effect = "Allow"
        Action = [
          "ecr:GetAuthorizationToken"
        ]
        Resource = "*"
      },
      # ECR push権限
      {
        Effect = "Allow"
        Action = [
          "ecr:PutImage",
          "ecr:BatchCheckLayerAvailability",
          "ecr:InitiateLayerUpload",
          "ecr:UploadLayerPart",
          "ecr:CompleteLayerUpload"
        ]
        Resource = var.cicd_target_repo
      },
      # ECRタスク定義の登録
      {
        Effect = "Allow"
        Action = [
          "ecs:RegisterTaskDefinition",
          "ecs:DescribeTaskDefinition"
        ]
        Resource = "*"
      },
      # ECSサービスの更新・参照
      {
        Effect = "Allow"
        Action = [
          "ecs:UpdateService",
          "ecs:DescribeServices"
        ]
        Resource = local.allow_access_services_for_cicd_user
      },
    ]
  })
}

# IAMロールにポリシーをアタッチ
resource "aws_iam_user_policy_attachment" "ecr_push_user_policy_attachment" {
  user       = aws_iam_user.ecr_push_user.name
  policy_arn = aws_iam_policy.ecr_push_user_policy.arn
}

################
# Lambda
################
# Lambda関数用のIAMロール
resource "aws_iam_role" "lambda_role" {
  name = "lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Sid    = ""
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      },
    ]
  })

  tags = {
    Name        = "lambda-role"
    Environment = var.environment
  }
}


resource "aws_iam_policy" "sqs_accessable_policy" {
  name = "sqs-accessable-policy"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:SendMessage",
          "sqs:GetQueueAttributes",
          "sqs:ChangeMessageVisibility"
        ]
        Resource = var.sqs_queues_arns
      },
    ]
  })
}

# ポリシーをロールにアタッチ
resource "aws_iam_role_policy_attachment" "lambda_basic" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# VPC実行用ロール
resource "aws_iam_role_policy_attachment" "lambda_vpc_execution" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_role_policy_attachment" "lambda_sqs" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = aws_iam_policy.sqs_accessable_policy.arn
}

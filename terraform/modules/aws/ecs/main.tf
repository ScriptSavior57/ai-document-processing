################
# ECS Cluster
################
# Frontend
resource "aws_ecs_cluster" "webservice_cluster" {
  name = "webservice-cluster"

  setting {
    name  = "containerInsights"
    value = "disabled"
  }

  tags = {
    Name        = "app-project-ecs-webservice-cluster"
    Environment = var.environment
  }
}

################
# ECS Task Definition
################
# Frontend
resource "aws_ecs_task_definition" "frontend_task" {
  family                   = "app-project-ecs-frontend-task"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.frontend_container_cpu
  memory                   = var.frontend_container_memory
  execution_role_arn       = var.frontend_task_execution_role_arn
  track_latest             = true

  container_definitions = jsonencode([
    {
      name      = "frontend"
      image     = var.frontend_container_image
      cpu       = var.frontend_container_cpu
      memory    = var.frontend_container_memory
      essential = true

      options = {
        awslogs-group  = "/aws/ecs/frontend"
        awslogs-region = var.region
      }

      portMappings = [
        {
          containerPort = var.frontend_container_port
          hostPort      = var.frontend_container_port
          protocol      = "tcp"
        }
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = "app-project-frontend-log"
          "awslogs-region"        = var.region
          "awslogs-stream-prefix" = "ecs"
          "awslogs-create-group"  = "true"
        }
      }
    }
  ])

  lifecycle {
    ignore_changes = all
  }

  tags = {
    Name        = "app-project-ecs-task"
    Environment = var.environment
  }
}

# Backend
resource "aws_ecs_task_definition" "backend_task" {
  family                   = "app-project-ecs-backend-task"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.backend_container_cpu
  memory                   = var.backend_container_memory
  execution_role_arn       = var.backend_task_execution_role_arn
  task_role_arn            = var.backend_task_role_arn
  track_latest             = true

  container_definitions = jsonencode([
    {
      name      = "backend"
      image     = var.backend_container_image
      cpu       = var.backend_container_cpu
      memory    = var.backend_container_memory
      essential = true

      secrets = [
        for name, arn in local.backend_secret_manager_env : {
          name      = name
          valueFrom = arn
        }
      ]

      options = {
        awslogs-group  = "/aws/ecs/backend"
        awslogs-region = var.region
      }

      portMappings = [
        {
          containerPort = var.backend_container_port
          hostPort      = var.backend_container_port
          protocol      = "tcp"
        }
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = "app-project-backend-log"
          "awslogs-region"        = var.region
          "awslogs-stream-prefix" = "ecs"
          "awslogs-create-group"  = "true"
        }
      }
    }
  ])

  tags = {
    Name        = "app-project-ecs-task"
    Environment = var.environment
  }
}

################
# ECS Service
################
# Frontend
resource "aws_ecs_service" "frontend_service" {
  name            = "app-project-ecs-frontend-service"
  cluster         = aws_ecs_cluster.webservice_cluster.id
  task_definition = aws_ecs_task_definition.frontend_task.arn
  desired_count   = var.frontend_min_container_num
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = var.frontend_subnet_ids
    security_groups  = [var.ecs_security_group]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = var.frontend_target_group_arn
    container_name   = "frontend"
    container_port   = var.frontend_container_port
  }

  tags = {
    Name        = "app-project-ecs-api-service"
    Environment = var.environment
  }

  lifecycle {
    ignore_changes = [
      task_definition,
      desired_count
    ]
  }
}

# Backend
resource "aws_ecs_service" "backend_service" {
  name            = "app-project-ecs-backend-service"
  cluster         = aws_ecs_cluster.webservice_cluster.id
  task_definition = aws_ecs_task_definition.backend_task.arn
  desired_count   = var.backend_min_container_num
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = var.backend_subnet_ids
    security_groups  = [var.ecs_security_group]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = var.backend_target_group_arn
    container_name   = "backend"
    container_port   = var.backend_container_port
  }

  tags = {
    Name        = "app-project-ecs-api-service"
    Environment = var.environment
  }

  lifecycle {
    ignore_changes = [
      task_definition,
      desired_count
    ]
  }
}


################
# ECS Autoscaling
################
# Frontend
resource "aws_appautoscaling_target" "frontend_as_target" {
  max_capacity       = var.frontend_max_container_num
  min_capacity       = var.frontend_min_container_num
  resource_id        = "service/${aws_ecs_cluster.webservice_cluster.name}/${aws_ecs_service.frontend_service.name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}

# Auto Scaling Policy (CPU使用率ベース)
resource "aws_appautoscaling_policy" "frontend_ecs_policy_cpu" {
  name               = "ecs-autoscale-cpu-policy"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.frontend_as_target.resource_id
  scalable_dimension = aws_appautoscaling_target.frontend_as_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.frontend_as_target.service_namespace

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
    target_value       = 80.0 # CPU使用率が80%を目標値とする
    scale_in_cooldown  = 300  # スケールイン時のクールダウン（秒）
    scale_out_cooldown = 60   # スケールアウト時のクールダウン（秒）
  }
}

# Auto Scaling Policy (メモリ使用率ベース)
resource "aws_appautoscaling_policy" "frontend_ecs_policy_memory" {
  name               = "ecs-autoscale-memory-policy"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.frontend_as_target.resource_id
  scalable_dimension = aws_appautoscaling_target.frontend_as_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.frontend_as_target.service_namespace

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageMemoryUtilization"
    }
    target_value       = 80.0 # メモリ使用率が80%を目標値とする
    scale_in_cooldown  = 300
    scale_out_cooldown = 60
  }
}

# Backend
resource "aws_appautoscaling_target" "backend_as_target" {
  max_capacity       = var.backend_max_container_num
  min_capacity       = var.backend_min_container_num
  resource_id        = "service/${aws_ecs_cluster.webservice_cluster.name}/${aws_ecs_service.backend_service.name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}

# Auto Scaling Policy (CPU使用率ベース)
resource "aws_appautoscaling_policy" "backend_ecs_policy_cpu" {
  name               = "ecs-autoscale-cpu-policy"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.backend_as_target.resource_id
  scalable_dimension = aws_appautoscaling_target.backend_as_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.backend_as_target.service_namespace

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
    target_value       = 80.0 # CPU使用率が80%を目標値とする
    scale_in_cooldown  = 300  # スケールイン時のクールダウン（秒）
    scale_out_cooldown = 60   # スケールアウト時のクールダウン（秒）
  }
}

# Auto Scaling Policy (メモリ使用率ベース)
resource "aws_appautoscaling_policy" "backend_ecs_policy_memory" {
  name               = "ecs-autoscale-memory-policy"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.backend_as_target.resource_id
  scalable_dimension = aws_appautoscaling_target.backend_as_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.backend_as_target.service_namespace

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageMemoryUtilization"
    }
    target_value       = 80.0 # メモリ使用率が80%を目標値とする
    scale_in_cooldown  = 300
    scale_out_cooldown = 60
  }
}

###
# GPU Environment
###
resource "aws_batch_compute_environment" "gpu_compute_env" {
  compute_environment_name = "gpu-compute-environment"

  compute_resources {
    type          = "EC2"
    max_vcpus     = 2048
    min_vcpus     = 0
    desired_vcpus = 0

    instance_type = [
      "g4dn.xlarge"
    ]

    subnets            = var.subnet_ids
    security_group_ids = [var.batch_sg]
    instance_role      = var.instance_role_arn
  }

  service_role = var.service_role_arn
  type         = "MANAGED"
  state        = "ENABLED"
}

resource "aws_batch_job_queue" "gpu_job_queue" {
  name     = "gpu-job-queue"
  state    = "ENABLED"
  priority = 1

  compute_environment_order {
    order               = 1
    compute_environment = aws_batch_compute_environment.gpu_compute_env.arn
  }
}

resource "aws_batch_job_definition" "gpu_job" {
  for_each = local.gpu_compute_containers

  name = "gpu-job-${each.key}"
  type = "container"

  container_properties = jsonencode({
    image = var.ecr_batch_repos[each.key].repository_url
    resourceRequirements = [
      {
        type  = "VCPU"
        value = "2"
      },
      {
        type  = "MEMORY"
        value = "4096"
      },
      {
        type  = "GPU"
        value = "1"
      }
    ]

    environment = [
      for name, value in(
        each.value.env == "s3" ? local.s3_accessable_env : local.rds_accessable_env
        ) : {
        name  = name
        value = value
      }
    ]

    secrets = [
      for name, value in(
        each.value.env == "s3" ? local.s3_secret_manager_env : local.rds_secret_manager_env
        ) : {
        name      = name
        valueFrom = value
      }
    ]

    executionRoleArn = var.execution_role_arn
    jobRoleArn       = var.execution_role_arn
  })
}


###
# Non GPU Environment (Fargate)
###
resource "aws_batch_compute_environment" "fargate_compute_env" {
  compute_environment_name = "fargate-compute-environment"

  compute_resources {
    type      = "FARGATE"
    max_vcpus = 1024

    subnets            = var.subnet_ids
    security_group_ids = [var.batch_sg]
  }

  service_role = var.service_role_arn
  type         = "MANAGED"
  state        = "ENABLED"
}

resource "aws_batch_job_queue" "fargate_job_queue" {
  name     = "fargate-job-queue"
  state    = "ENABLED"
  priority = 1

  compute_environment_order {
    order               = 1
    compute_environment = aws_batch_compute_environment.fargate_compute_env.arn
  }
}

resource "aws_batch_job_definition" "fargate_job" {
  for_each = local.nongpu_compute_comtainers

  name = "fargate-job-${each.key}"
  type = "container"

  platform_capabilities = ["FARGATE"]

  container_properties = jsonencode({
    image = var.ecr_batch_repos[each.key].repository_url
    resourceRequirements = [
      {
        type  = "VCPU"
        value = "1"
      },
      {
        type  = "MEMORY"
        value = "2048"
      }
    ]

    environment = [
      for name, value in(
        each.value.env == "s3" ? local.s3_accessable_env : local.rds_accessable_env
        ) : {
        name  = name
        value = value
      }
    ]

    secrets = [
      for name, value in(
        each.value.env == "s3" ? local.s3_secret_manager_env : local.rds_secret_manager_env
        ) : {
        name      = name
        valueFrom = value
      }
    ]

    executionRoleArn = var.execution_role_arn
    jobRoleArn       = var.execution_role_arn
    networkConfiguration = {
      assignPublicIp = "ENABLED"
    }
  })
}

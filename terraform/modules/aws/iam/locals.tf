locals {
  ecs_frontend_service_arn = "arn:aws:ecs:${var.region}:${data.aws_caller_identity.current.account_id}:service/${var.ecs_cluster_name}/${var.ecs_frontend_service_name}"
  ecs_backend_service_arn  = "arn:aws:ecs:${var.region}:${data.aws_caller_identity.current.account_id}:service/${var.ecs_cluster_name}/${var.ecs_backend_service_name}"

  allow_access_services_for_cicd_user = [
    local.ecs_frontend_service_arn,
    local.ecs_backend_service_arn
  ]
}

output "ecs_cluster_name" {
    value = aws_ecs_cluster.webservice_cluster.name
}

output "ecs_frontend_service_name" {
    value = aws_ecs_service.frontend_service.name
}

output "ecs_backend_service_name" {
    value = aws_ecs_service.backend_service.name
}
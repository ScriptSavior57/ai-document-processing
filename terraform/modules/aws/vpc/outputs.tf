output "vpc_id" {
    value = aws_vpc.main.id
}

output "rds_sg_id" {
    value = aws_security_group.rds.id
}

output "ecs_sg_id" {
    value = aws_security_group.ecs_tasks.id
}

output "alb_sg_ids" {
    value = local.lb_security_groups
}

output "batch_sg_id" {
    value = aws_security_group.batch.id
}

output "public_subnet_ids" {
    value = aws_subnet.public[*].id
}

output "public_batch_subnet_ids" {
    value = aws_subnet.public_batch[*].id
}

output "rds_subnet_ids" {
    value = aws_subnet.private[*].id
}

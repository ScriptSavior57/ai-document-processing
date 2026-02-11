output "frontend_tg_arn" {
    value = aws_lb_target_group.frontend_tg.arn
}

output "backend_tg_arn" {
    value = aws_lb_target_group.backend_tg.arn
}

output "lb_dns_name" {
    value = aws_lb.main.dns_name

}
output "lb_zone_id" {
    value = aws_lb.main.zone_id
}
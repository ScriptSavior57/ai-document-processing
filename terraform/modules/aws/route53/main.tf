# Zone 
resource "aws_route53_zone" "app_zone"{
  name = var.domain_name

  lifecycle {
    prevent_destroy = true
  }
}

# Record
resource "aws_route53_record" "backend" {
  zone_id = aws_route53_zone.app_zone.zone_id
  name    = var.frontend_domain
  type    = "A"

  alias {
    name                   = var.lb_dns_name
    zone_id                = var.lb_zone_id
    evaluate_target_health = false
  }
}

resource "aws_route53_record" "frontend" {
  zone_id = aws_route53_zone.app_zone.zone_id
  name    = var.backend_domain
  type    = "A"

  alias {
    name                   = var.lb_dns_name
    zone_id                = var.lb_zone_id
    evaluate_target_health = false
  }
}

# Record (Certificate verify)
resource "aws_route53_record" "frontend_acm_verify" {
  name            = var.frontend_validation_options.*.resource_record_name[0]
  records         = [var.frontend_validation_options.*.resource_record_value[0]]
  type            = var.frontend_validation_options.*.resource_record_type[0]

  allow_overwrite = true
  ttl             = "300"
  zone_id         = aws_route53_zone.app_zone.id
}

resource "aws_route53_record" "backend_acm_verify" {
  name            = var.backend_validation_options.*.resource_record_name[0]
  records         = [var.backend_validation_options.*.resource_record_value[0]]
  type            = var.backend_validation_options.*.resource_record_type[0]

  allow_overwrite = true
  ttl             = "300"
  zone_id         = aws_route53_zone.app_zone.id
}

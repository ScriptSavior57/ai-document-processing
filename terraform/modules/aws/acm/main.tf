# Frontend
resource "aws_acm_certificate" "frontend_cert" {
  domain_name       = var.frontend_domain
  validation_method = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_acm_certificate_validation" "frontend_cert" {
  certificate_arn = aws_acm_certificate.frontend_cert.arn
}


# Backend
resource "aws_acm_certificate" "backend_cert" {
  domain_name       = var.backend_domain
  validation_method = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_acm_certificate_validation" "backend_cert" {
  certificate_arn = aws_acm_certificate.backend_cert.arn
}

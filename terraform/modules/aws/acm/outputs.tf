output "frontend_cert_arn" {
  value = aws_acm_certificate.frontend_cert.arn
}

output "backend_cert_arn" {
  value = aws_acm_certificate.backend_cert.arn
}

output "frontend_validation_options" {
  value = aws_acm_certificate.frontend_cert.domain_validation_options
}

output "backend_validation_options" {
  value = aws_acm_certificate.backend_cert.domain_validation_options
}

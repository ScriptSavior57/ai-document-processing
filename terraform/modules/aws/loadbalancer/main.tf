################
# Application Load Balancer
################
resource "aws_lb" "main" {
  name               = "app-project-web-lb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = var.alb_sg_ids
  subnets            = var.public_subnet_ids

  enable_deletion_protection = false

  tags = {
    Name        = "app-project-web-alb"
    Environment = var.environment
  }

  lifecycle {
    create_before_destroy = true
  }
}


################
# Target Group 
################
# Frontend
resource "aws_lb_target_group" "frontend_tg" {
  name        = "app-project-front-alb-tg"
  port        = 80
  protocol    = "HTTP"
  vpc_id      = var.vpc_id
  target_type = "ip"

  health_check {
    enabled             = true
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 5
    interval            = 30
    path                = "/api/health"
    matcher             = "200"
  }

  tags = {
    Name        = "app-project-front-alb-tg"
    Environment = var.environment
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Backend
resource "aws_lb_target_group" "backend_tg" {
  name        = "app-project-api-alb-tg"
  port        = 80
  protocol    = "HTTP"
  vpc_id      = var.vpc_id
  target_type = "ip"

  health_check {
    enabled             = true
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 5
    interval            = 30
    path                = "/"
    matcher             = "200"
  }

  tags = {
    Name        = "app-project-api-alb-tg"
    Environment = var.environment
  }

  lifecycle {
    create_before_destroy = true
  }
}


################
# ALB Listener
################
# http listener
resource "aws_lb_listener" "http_lister" {
  load_balancer_arn = aws_lb.main.arn
  port              = "80"
  protocol          = "HTTP"

  default_action {
    type = "redirect"

    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }

  tags = {
    Name        = "app-project-lb-http-listener"
    Environment = var.environment
  }

  lifecycle {
    create_before_destroy = true
  }
}

# https listener
resource "aws_lb_listener" "https_listener" {
  load_balancer_arn = aws_lb.main.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS-1-2-2017-01"
  # Use frontend ssl cert to default
  certificate_arn   = var.frontend_cert_arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.frontend_tg.arn
  }

  tags = {
    Name        = "app-project-lb-https-listener"
    Environment = var.environment
  }

  lifecycle {
    create_before_destroy = true
  }
}
################
# Listener Certificate
################
resource "aws_lb_listener_certificate" "backend_cert" {
  listener_arn    = aws_lb_listener.https_listener.arn
  certificate_arn = var.backend_cert_arn

  lifecycle {
    create_before_destroy = true
  }
}


################
# Listener Rule
################
# Frontend listener rule
# [Rule] Header Match -> Host: var.frontend_domain
resource "aws_lb_listener_rule" "frontend" {
  listener_arn = aws_lb_listener.https_listener.arn
  priority     = 100

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.frontend_tg.arn
  }

  condition {
    host_header {
      values = [var.frontend_domain]
    }
  }

  tags = {
    Name = "app-project-frontend-listener-rule"
    Environment = var.environment
  }

  lifecycle {
    create_before_destroy = true
    ignore_changes = [ condition ]
  }
}

# Backend listener rule
# [Rule] Header Match -> Host: var.backend_domain
resource "aws_lb_listener_rule" "backend" {
  listener_arn = aws_lb_listener.https_listener.arn
  priority     = 200

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.backend_tg.arn
  }

  condition {
    host_header {
      values = [var.backend_domain]
    }
  }

  tags = {
    Name = "app-project-backend-listener-rule"
    Environment = var.environment
  }

  lifecycle {
    create_before_destroy = true
    ignore_changes = [ condition ]
  }
}

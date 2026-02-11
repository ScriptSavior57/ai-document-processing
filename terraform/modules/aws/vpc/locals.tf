locals {
  lb_security_groups = concat(
    [
      aws_security_group.alb_customer_sg.id,
      aws_security_group.alb_developper_sg.id
    ],
    var.is_allow_global_access ? [aws_security_group.alb_global_sg.id] : []
  )
}

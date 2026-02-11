output "data2" {
    value = local.batch_container_info
}

output "step_function_arn" {
    value = aws_sfn_state_machine.batch_workflow.arn
}

locals {
  # map key change from id to name
  __batch_container = {
    for container in var.batch_containers:
    container.name => container
  }

  # concatinate arn to local.__batch_container
  batch_container_with_arn = {
    for key in distinct(concat(keys(local.__batch_container), keys(var.job_definition_arns))):
    key => merge(
      lookup(local.__batch_container, key, {}),
      lookup(var.job_definition_arns, key, {})
    )
  }

  # map key change from name to id
  # Facilitates startup sequence control
  batch_container_info = {
    for container in local.batch_container_with_arn: 
    container.id => container
  }
}

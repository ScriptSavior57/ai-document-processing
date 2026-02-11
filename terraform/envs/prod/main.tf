#####
# Azure Resources
#####
module "document_intelligence" {
  source = "../../modules/azure/document_intelligence"

  is_use_azure_ai_free_plan = var.is_use_azure_ai_free_plan
}

#####
# Docker Resources
#####
module "init_docker_image" {
  source     = "../../modules/docker/init"
  depends_on = [module.ecr]

  frontend_repo_url = module.ecr.frontend_repo_url
  backend_repo_url  = module.ecr.backend_repo_url
}

#####
# AWS Resources
#####
module "vpc" {
  source = "../../modules/aws/vpc"

  environment            = var.environment
  is_allow_global_access = var.is_allow_global_access
}

module "sqs" {
  source = "../../modules/aws/sqs"

  environment = var.environment
}

module "iam" {
  source = "../../modules/aws/iam"

  environment               = var.environment
  region                    = var.region
  secrets_arns              = module.secrets_manager.secrets_arns
  s3_bucket_names           = module.s3.bucket_names
  cicd_target_repo          = module.ecr.cicd_target_repo
  ecs_cluster_name          = module.ecs.ecs_cluster_name
  ecs_frontend_service_name = module.ecs.ecs_frontend_service_name
  ecs_backend_service_name  = module.ecs.ecs_backend_service_name
  sqs_queues_arns           = module.sqs.sqs_queues_arns
}

module "s3" {
  source = "../../modules/aws/s3"

  environment = var.environment
}

module "loadbalancer" {
  source = "../../modules/aws/loadbalancer"

  environment       = var.environment
  frontend_domain   = var.frontend_domain
  backend_domain    = var.backend_domain
  vpc_id            = module.vpc.vpc_id
  alb_sg_ids        = module.vpc.alb_sg_ids
  public_subnet_ids = module.vpc.public_subnet_ids
  frontend_cert_arn = module.acm.frontend_cert_arn
  backend_cert_arn  = module.acm.backend_cert_arn
}

module "ecr" {
  source = "../../modules/aws/ecr"

  batch_containers = var.batch_containers
}

module "acm" {
  source          = "../../modules/aws/acm"
  frontend_domain = var.frontend_domain
  backend_domain  = var.backend_domain
}

module "route53" {
  source = "../../modules/aws/route53"

  domain_name                 = var.domain_name
  frontend_domain             = var.frontend_domain
  backend_domain              = var.backend_domain
  frontend_validation_options = module.acm.frontend_validation_options
  backend_validation_options  = module.acm.backend_validation_options
  lb_dns_name                 = module.loadbalancer.lb_dns_name
  lb_zone_id                  = module.loadbalancer.lb_zone_id
}

module "ecs" {
  source     = "../../modules/aws/ecs"
  depends_on = [module.init_docker_image]

  region      = var.region
  environment = var.environment

  # frontend
  frontend_container_cpu           = var.frontend_container_cpu
  frontend_container_memory        = var.frontend_container_memory
  frontend_task_execution_role_arn = module.iam.execution_role_arn
  frontend_container_image         = "${module.ecr.frontend_repo_url}:latest"
  frontend_container_port          = var.frontend_container_port
  frontend_min_container_num       = var.frontend_min_container_num
  frontend_max_container_num       = var.frontend_max_container_num
  frontend_subnet_ids              = module.vpc.public_subnet_ids
  frontend_target_group_arn        = module.loadbalancer.frontend_tg_arn

  # backend
  backend_container_cpu           = var.backend_container_cpu
  backend_container_memory        = var.backend_container_memory
  backend_task_execution_role_arn = module.iam.execution_role_arn
  backend_task_role_arn           = ""
  backend_container_image         = "${module.ecr.backend_repo_url}:latest"
  backend_container_port          = var.backend_container_port
  backend_min_container_num       = var.backend_min_container_num
  backend_max_container_num       = var.backend_max_container_num
  backend_subnet_ids              = module.vpc.public_subnet_ids
  backend_target_group_arn        = module.loadbalancer.backend_tg_arn

  # General
  ecs_security_group    = module.vpc.ecs_sg_id
  container_secrets_arn = module.secrets_manager.container_secrets_arn

}

module "rds" {
  source = "../../modules/aws/rds"

  environment         = var.environment
  is_rds_available_ha = var.is_rds_available_ha
  rds_instance_type   = var.rds_instance_type

  subnet_ids           = module.vpc.rds_subnet_ids
  db_security_group_id = module.vpc.rds_sg_id
}

module "batch" {
  source     = "../../modules/aws/batch"
  depends_on = [module.iam]

  region           = var.region
  batch_containers = var.batch_containers

  container_secrets_arn = module.secrets_manager.container_secrets_arn

  subnet_ids      = module.vpc.public_batch_subnet_ids
  batch_sg        = module.vpc.batch_sg_id
  ecr_batch_repos = module.ecr.batch_repos
  s3_bucket_names = module.s3.bucket_names

  instance_role_arn     = module.iam.instance_profile_arn
  instance_profile_name = module.iam.instance_profile_name
  service_role_arn      = module.iam.service_role_arn
  execution_role_arn    = module.iam.execution_role_arn
}

module "lambda" {
  source = "../../modules/aws/lambda"

  environment             = var.environment
  lambda_role_arn         = module.iam.lambda_role_arn
  public_batch_subnet_ids = module.vpc.public_batch_subnet_ids
  batch_sg_id             = module.vpc.batch_sg_id
  sqs_main_queue_arn      = module.sqs.sqs_main_queue_arn

  db_host = module.rds.endpoint
  db_name = module.rds.db_name
  db_user = module.rds.username
  db_pass = module.rds.password
}

module "step_functions" {
  source = "../../modules/aws/step_functions"

  batch_containers        = var.batch_containers
  job_definition_arns     = module.batch.job_definition_arns
  step_functions_role_arn = module.iam.stepfunctions_role_arn
  sqs_main_queue_url      = module.sqs.sqs_main_queue_url
  lambda_arn              = module.lambda.lambda_arn
}

module "secrets_manager" {
  source = "../../modules/aws/secrets_manager"

  environment          = var.environment
  region               = var.region
  jwt_hs256_secret_key = var.jwt_hs256_secret_key

  # S3
  s3_pdf_files_bucket_name        = module.s3.bucket_names[0]
  s3_structured_data_bucket_name  = module.s3.bucket_names[2]

  # step function
  step_function_arn = module.step_functions.step_function_arn

  # batch
  batch_job_queue   = module.batch.batch5_jobqueue
  batch_job_definition = module.batch.batch5_jobdefinition

  # IAM
  ecs_backend_iam_user_key = module.iam.ecs_backend_iam_user_key

  # Amazon RDS
  db_endpoint = module.rds.endpoint
  db_username = module.rds.username
  db_password = module.rds.password
  db_dbname   = module.rds.db_name

  # Azure Document Intelligence
  document_intelligence_endpoint = module.document_intelligence.endpoint
  document_intelligence_key      = module.document_intelligence.primary_access_key
}

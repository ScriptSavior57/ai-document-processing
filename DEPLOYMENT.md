# Deployment Guide

This file explains how to run the project in development and production, with steps for building, deploying, and managing common operational tasks.

Contents
- Local development (quick)
- Development deployment (cloud)
- Production deployment (cloud)
- Database migrations and backups
- CI/CD & recommended workflows
- Rollback and maintenance

---

## 1. Local Development (quick)

Use Docker Compose to run a full local stack (MySQL, backend, frontend).

```bash
# from repo root
docker compose -f docker-compose.dev.yml -f docker-compose.override.yml up --build

# Backend logs accessible on port 8000, frontend on 3000
# To stop: Ctrl+C then
docker compose down -v
```

If you prefer not to use Docker, run backend and frontend separately (see `RUNNING.md`).

## 2. Development Deployment (cloud)

Goal: provision dev cloud resources (VPC, RDS, ECS or App Service, S3, Azure Document Intelligence) using Terraform and deploy application images.

Prerequisites:
- AWS account and CLI configured or Azure account for Document Intelligence
- ECR / Container registry access
- Terraform installed

Steps:

1. Prepare Terraform vars

```bash
cp terraform.tfvars.example terraform.tfvars
# edit terraform.tfvars with your values (aws_region, buckets, mysql credentials)
```

2. Initialize and apply Terraform (dev)

```bash
cd terraform/envs/dev
terraform init
terraform apply
```

This will create cloud resources including an RDS instance and S3 buckets (depending on the environment configuration).

3. Build and push container images

```bash
# Build backend image and push to registry (example uses ECR)
cd apps/backend
docker build -t <registry>/app-backend:dev -f Dockerfile.dev .
docker push <registry>/app-backend:dev

# Build frontend image
cd ../../apps/frontend
docker build -t <registry>/app-frontend:dev -f Dockerfile.dev .
docker push <registry>/app-frontend:dev
```

4. Deploy containers

- If using ECS: update task definitions to use new image tags and update services (via Terraform or AWS CLI).
- If using other orchestrators: follow that provider's deployment steps.

5. Configure environment

- Set runtime environment variables (DB connection, AWS keys, Azure keys, JWT secret) in the hosting environment or secret manager (AWS Secrets Manager, Parameter Store, or Azure Key Vault).

## 3. Production Deployment (cloud)

Production is the same flow as dev but with stricter steps: use `terraform/envs/prod`, immutable image tags, and deploy behind load balancers.

Recommended steps:

1. Prepare `terraform.tfvars` for prod (use secure storage for credentials).

2. Run Terraform with remote state and locking (S3 backend / DynamoDB lock for AWS):

```bash
cd terraform/envs/prod
terraform init
terraform apply
```

3. Build production images with CI (use CI pipeline to build and push images to ECR/ACR):

- Use semantic versioning or commit SHA tags, e.g. `app-backend:2026.02.11-abcdef`.

4. Update orchestration (ECS / Kubernetes / App Service):

- For ECS: update task definition JSON with the new image and run `aws ecs update-service` or reapply Terraform if task def managed in IaC.

5. Run migrations and seed data before switching traffic:

```bash
# Run Alembic migrations against production DB
poetry run alembic upgrade head
```

6. Smoke test and enable traffic

- Run health checks and integration tests against staging/prod endpoints before enabling full traffic.

## 4. Database migrations & backups

- Migrations: Alembic is used. Always run `alembic upgrade head` during deploys (in a maintenance window for major schema changes).
- Backups: configure automated backups for RDS (daily snapshots) and export/backup S3 objects as needed.

## 5. CI/CD & Recommended Workflows

- CI: A sample `ci.yml` exists under `.github/workflows` for tests and builds.
- CD (suggestion): Use GitHub Actions or another CD pipeline to:
  - Build images on merge to `main`
  - Push images to registry
  - Run `terraform plan` in a PR and `terraform apply` after approval for infra changes (use separate pipeline for state modifications)
  - Run migration job using a controlled runner before updating services

Example GitHub Actions flow:

- `on: push` to `main` → run tests → build images → push to registry → trigger deploy workflow
- Deploy workflow: pin image tags, run migration job, update services, run smoke tests

## 6. Rollback & Maintenance

- Rollback strategy: keep previous image tags available; if the new deployment fails, update service to previous image tag.
- Database rollbacks are hard — prefer forward-incompatible, backward-compatible migration patterns and data migrations.

## 7. Secrets & Configuration Management

- Use a secrets manager (AWS Secrets Manager / SSM Parameter Store / Azure Key Vault)
- Do NOT store secrets in Git or Terraform files. Use `terraform.tfvars` with exclusions or environment variables injected into CI/CD.

## 8. Monitoring & Logging

- Application logs: ship to CloudWatch / Azure Monitor
- Metrics: instrument endpoints and background jobs; use Prometheus/Grafana or cloud-managed monitoring
- Alerts: set up alerts for failed jobs, high error rates, and resource saturation

## Troubleshooting Tips

- If backend cannot connect to DB: verify security groups, network/subnet, and that RDS accepts connections from the ECS tasks or container.
- If S3 operations fail: confirm IAM policies and bucket permissions.
- Azure Document Intelligence errors: check quota, key validity, and supported API usage.

---

If you want, I can also:
- add a `Makefile` with `make dev`, `make build`, `make deploy-dev`, `make deploy-prod` commands
- create GitHub Actions CD workflow templates for automated deploys

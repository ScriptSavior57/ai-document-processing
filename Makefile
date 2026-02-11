SHELL := /bin/bash
.PHONY: dev backend-local frontend-local test build-images push-images tf-init tf-apply docker-up docker-down

REGISTRY ?= your-registry.example.com/your-org
TAG ?= latest
ENV ?= dev

dev:
	docker compose -f docker-compose.dev.yml -f docker-compose.override.yml up --build

backend-local:
	cd apps/backend && poetry install && poetry run uvicorn app.main:app --reload --port 8000

frontend-local:
	cd apps/frontend && npm install && npm run dev

test:
	cd apps/backend && poetry run pytest

build-images:
	docker build -t $(REGISTRY)/app-backend:$(TAG) -f apps/backend/Dockerfile.dev apps/backend
	docker build -t $(REGISTRY)/app-frontend:$(TAG) -f apps/frontend/Dockerfile.dev apps/frontend

push-images:
	@echo "Logging into registry..."
	@echo $(REGISTRY_PASSWORD) | docker login $(REGISTRY_HOST) --username $(REGISTRY_USERNAME) --password-stdin
	docker push $(REGISTRY)/app-backend:$(TAG)
	docker push $(REGISTRY)/app-frontend:$(TAG)

tf-init:
	cd terraform/envs/$(ENV) && terraform init

tf-apply:
	cd terraform/envs/$(ENV) && terraform apply -auto-approve

docker-up:
	docker compose -f docker-compose.dev.yml -f docker-compose.override.yml up --build -d

docker-down:
	docker compose -f docker-compose.dev.yml -f docker-compose.override.yml down -v
# Makefile

.PHONY: help local-build local-up local-down local-down-v dev-build dev-up dev-down dev-down-v prod-build prod-up prod-down prod-down-v lint lint-fix test fe-shell be-shell be-logs fe-logs

# デフォルトターゲットをhelpにする
.DEFAULT_GOAL := help

# ヘルプメッセージ
help:
	@echo "Usage: make [target]"
	@echo ""
	@echo "Environment Commands:"
	@echo "  local-build   🏗️  Build containers for local development"
	@echo "  local-up      🚀 Start local development environment"
	@echo "  local-down    🛑 Stop local development environment"
	@echo "  local-down-v  🗑️  Stop local development environment and remove volumes"
	@echo ""
	@echo "  dev-build     🏗️  Build containers for development server"
	@echo "  dev-up        🚀 Start development server environment"
	@echo "  dev-down      🛑 Stop development server environment"
	@echo "  dev-down-v    🗑️  Stop development server environment and remove volumes"
	@echo ""
	@echo "  prod-build    🏗️  Build containers for production server"
	@echo "  prod-up       🚀 Start production server environment"
	@echo "  prod-down     🛑 Stop production server environment"
	@echo "  prod-down-v   🗑️  Stop production server environment and remove volumes"
	@echo ""
	@echo "Development Commands:"
	@echo "  lint          🔍 Run linters"
	@echo "  lint-fix      🔧 Run linters and fix issues"
	@echo "  test          🧪 Run tests"
	@echo "  fe-shell      💻 Open shell in frontend container"
	@echo "  be-shell      💻 Open shell in backend container"
	@echo "  fe-logs       📋 Show frontend logs"
	@echo "  be-logs       📋 Show backend logs"
	@echo ""
	@echo "LocalStack Commands:"
	@echo "  local-setup              Complete LocalStack environment setup"
	@echo "  local-deploy-all         Deploy all LocalStack resources"
	@echo ""
	@echo "  local-tf-init            Initialize Terraform"
	@echo "  local-tf-plan            Plan Terraform changes"
	@echo "  local-tf-apply           Apply Terraform configuration"
	@echo "  local-tf-destroy         Destroy Terraform resources"
	@echo "  local-infra-deploy       Deploy LocalStack infrastructure"
	@echo "  local-infra-destroy      Destroy LocalStack infrastructure"
	@echo ""
	@echo "  local-lambda-build       Build Lambda package"
	@echo "  local-lambda-deploy      Deploy Lambda to LocalStack"
	@echo "  local-lambda-update      Update Lambda function code"
	@echo "  local-lambda-test        Test Lambda function"
	@echo "  local-lambda-logs        Show Lambda logs"
	@echo "  local-lambda-list        List Lambda functions"
	@echo ""
	@echo "  local-sqs-list           List SQS queues"
	@echo "  local-sqs-send           Send test message to SQS"
	@echo "  local-sqs-receive        Receive messages from SQS"
	@echo "  local-sqs-purge          Purge all messages from SQS"
	@echo ""
	@echo "  local-stepfunc-list      List Step Functions state machines"
	@echo "  local-stepfunc-start     Start Step Functions execution"
	@echo "  local-stepfunc-describe  Describe Step Functions state machine"
	@echo ""
	@echo "  local-batch-list-jobs      List Batch jobs"
	@echo "  local-batch-list-queues    List Batch job queues"
	@echo "  local-batch-submit-job     Submit test Batch job"
	@echo ""
	@echo "  local-batch-deploy-test    Build test batch image"
	@echo "  local-batch-deploy-upload  Build upload batch image"
	@echo "  local-batch-deploy-batch5  Build batch5 image"
	@echo "  local-batch-deploy-all     Build all batch images"
	@echo ""

# Local commands for entire stack
local-up:
	docker compose -f docker-compose.local.yml up -d

local-build:
	docker compose -f docker-compose.local.yml build

# Local commands for backend
local-be-build:
	docker compose -f docker-compose.local.yml build backend

local-be-up:
	docker compose -f docker-compose.local.yml up backend

local-be-down:
	docker compose -f docker-compose.local.yml down

local-be-down-v:
	docker compose -f docker-compose.local.yml down -v 

local-be-lint:
	docker compose -f docker-compose.local.yml run --rm backend poetry run ruff check app

local-be-lint-fix:
	docker compose -f docker-compose.local.yml run --rm backend poetry run ruff check --fix app

local-be-shell:
	docker compose -f docker-compose.local.yml run --rm backend /bin/bash

local-be-logs:
	docker compose -f docker-compose.local.yml logs -f backend

local-be-logs-tail:
	docker compose -f docker-compose.local.yml logs -f --tail 100 backend

# Local commands for frontend
local-fe-build:
	docker compose -f docker-compose.local.yml build frontend

local-fe-up:
	docker compose -f docker-compose.local.yml up frontend

local-fe-down:
	docker compose -f docker-compose.local.yml down frontend

local-fe-down-v:
	docker compose -f docker-compose.local.yml down -v frontend

local-fe-lint:
	docker compose -f docker-compose.local.yml run --rm frontend pnpm lint

local-fe-lint-fix:
	docker compose -f docker-compose.local.yml run --rm frontend pnpm lint:fix

local-fe-shell:
	docker compose -f docker-compose.local.yml run --rm frontend /bin/bash

local-fe-logs:
	docker compose -f docker-compose.local.yml logs -f frontend

local-fe-logs-tail:
	docker compose -f docker-compose.local.yml logs -f --tail 100 frontend

# Local commands for batch
local-batch-build:
	docker compose -f docker-compose.local.yml build batch

local-batch-up:
	docker compose -f docker-compose.local.yml up batch

local-batch-down:
	docker compose -f docker-compose.local.yml down batch

local-batch-down-v:
	docker compose -f docker-compose.local.yml down -v batch

local-batch-lint:
	docker compose -f docker-compose.local.yml run --rm batch poetry run ruff check batch

local-batch-lint-fix:
	docker compose -f docker-compose.local.yml run --rm batch poetry run ruff check --fix batch

local-batch-shell:
	docker compose -f docker-compose.local.yml run --rm batch /bin/bash

local-batch-logs:
	docker compose -f docker-compose.local.yml logs -f batch
	docker build -f apps/backend/Dockerfile.batch.local \
		-t app-project-batch:test ./apps/backend
	docker compose -f docker-compose.local.yml logs -f --tail 100 batch

local-down:
	docker compose -f docker-compose.local.yml down
	docker build -f apps/backend/Dockerfile.batch.local \
		-t app-project-batch:upload ./apps/backend
	docker compose -f docker-compose.local.yml down -v

# Development commands for backend
dev-be-build:
	docker build -f apps/backend/Dockerfile.batch.local \
		-t app-project-batch:batch5 ./apps/backend
dev-be-up:
	docker compose -f docker-compose.dev.yml up backend

dev-be-down:
	docker exec localstack awslocal batch submit-job \
		--job-name test-job-$(shell date +%s) \
		--job-queue app-project-batch-queue \
		--job-definition app-project-batch-job-1

dev-be-shell:
	docker compose -f docker-compose.dev.yml run --rm backend /bin/bash

dev-be-logs:
	docker compose -f docker-compose.dev.yml logs -f backend

dev-be-logs-tail:
	docker compose -f docker-compose.dev.yml logs -f --tail 100 backend

# Development commands for frontend
dev-fe-build:
	docker compose -f docker-compose.dev.yml build frontend

dev-fe-up:
	docker compose -f docker-compose.dev.yml up frontend

dev-fe-down:
	docker compose -f docker-compose.dev.yml down frontend

dev-fe-down-v:
	docker compose -f docker-compose.dev.yml down -v frontend

dev-fe-shell:
	docker compose -f docker-compose.dev.yml run --rm frontend /bin/bash

dev-fe-logs:
	docker compose -f docker-compose.dev.yml logs -f frontend

dev-fe-logs-tail:
	docker compose -f docker-compose.dev.yml logs -f --tail 100 frontend

# Lint commands
lint:
	docker compose -f docker-compose.local.yml run --rm frontend pnpm lint
	docker compose -f docker-compose.local.yml run --rm backend poetry run ruff check app

lint-fix:
	docker compose -f docker-compose.local.yml run --rm frontend pnpm lint:fix
	docker compose -f docker-compose.local.yml run --rm backend poetry run ruff check --fix app

# Test commands
test:
	docker compose -f docker-compose.local.yml run --rm backend poetry run pytest

# LocalStack commands for Lambda
local-lambda-build:
	@echo "🔨 Building Lambda package..."
	cd deployment/dev/lambda && \
	rm -rf package batch-listener.zip && \
	pip install -r requirements.txt -t package/ && \
	cp batch-listener.py package/ && \
	cd package && zip -r ../batch-listener.zip . && \
	cd .. && rm -rf package
	@echo "✅ Lambda package built: deployment/dev/lambda/batch-listener.zip"

local-lambda-deploy: local-lambda-build
	@echo "🚀 Deploying Lambda to LocalStack via Terraform..."
	cd terraform/localstack && \
	terraform init && \
	terraform apply -auto-approve

local-lambda-update: local-lambda-build
	@echo "🔄 Updating Lambda function code..."
	docker exec localstack awslocal lambda update-function-code \
		--function-name batch-listener \
		--zip-file fileb:///workspace/lambda/batch-listener.zip

local-lambda-test:
	@echo "🧪 Testing Lambda function..."
	docker exec localstack awslocal sqs send-message \
		--queue-url http://localhost:4566/000000000000/batchSQS \
		--message-body '{"generate_id":"TEST-001","batch_code":"batch_1","status":"SUCCESS"}'

local-lambda-logs:
	@echo "📋 Lambda execution logs:"
	docker exec localstack awslocal logs tail /aws/lambda/batch-listener --follow

local-lambda-list:
	@echo "📝 Lambda functions:"
	docker exec localstack awslocal lambda list-functions

# LocalStack SQS commands
local-sqs-list:
	@echo "📝 SQS queues:"
	docker exec localstack awslocal sqs list-queues

local-sqs-receive:
	@echo "📨 Receiving messages from batchSQS..."
	docker exec localstack awslocal sqs receive-message \
		--queue-url http://localhost:4566/000000000000/batchSQS

local-sqs-send:
	@echo "📤 Sending test message to batchSQS..."
	docker exec localstack awslocal sqs send-message \
		--queue-url http://localhost:4566/000000000000/batchSQS \
		--message-body '{"generate_id":"$(shell date +%s)","batch_code":"batch_1","status":"TRIGGERED"}'

local-sqs-purge:
	@echo "🗑️  Purging all messages from batchSQS..."
	docker exec localstack awslocal sqs purge-queue \
		--queue-url http://localhost:4566/000000000000/batchSQS

# LocalStack Step Functions commands
local-stepfunc-list:
	@echo "📝 Step Functions state machines:"
	docker exec localstack awslocal stepfunctions list-state-machines

local-stepfunc-start:
	@echo "▶️  Starting Step Functions execution..."
	docker exec localstack awslocal stepfunctions start-execution \
		--state-machine-arn arn:aws:states:us-east-1:000000000000:stateMachine:file-processing-pipeline-batch5 \
		--input '{"generation_id":"$(shell date +%s)","project_id":"P00001"}'

local-stepfunc-describe:
	@echo "ℹ️  Step Functions state machine details:"
	docker exec localstack awslocal stepfunctions describe-state-machine \
		--state-machine-arn arn:aws:states:us-east-1:000000000000:stateMachine:file-processing-pipeline-batch5

# LocalStack Batch commands
local-batch-list-jobs:
	@echo "📝 Batch jobs:"
	docker exec localstack awslocal batch list-jobs \
		--job-queue app-project-batch-queue

local-batch-list-queues:
	@echo "📝 Batch job queues:"
	docker exec localstack awslocal batch describe-job-queues

local-batch-submit-job:
	@echo "▶️  Submitting test Batch job..."
	docker exec localstack awslocal batch submit-job \
		--job-name test-job-$(shell date +%s) \
		--job-queue app-project-batch-queue \
		--job-definition app-project-batch-job-1

# LocalStack Terraform commands
local-tf-init:
	@echo "🔧 Initializing Terraform..."
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest init

local-tf-plan:
	@echo "📋 Planning Terraform changes..."
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest plan \
		-var="localstack_endpoint=http://host.docker.internal:4566"

local-tf-apply:
	@echo "✅ Applying Terraform configuration..."
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest apply -auto-approve \
		-var="localstack_endpoint=http://host.docker.internal:4566"

local-tf-destroy:
	@echo "🗑️  Destroying Terraform resources..."
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest destroy -auto-approve \
		-var="localstack_endpoint=http://host.docker.internal:4566"

local-tf-output:
	@echo "📊 Terraform outputs:"
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest output

# Legacy commands for backward compatibility
include apps/backend/Makefile.include
include apps/frontend/Makefile.include

# LocalStack Batch デプロイメント
local-batch-deploy-test:
	@echo "🔨 Building test batch image..."
	docker build -f apps/backend/Dockerfile.batch.local \
		-t app-project-app-batch:test ./apps/backend
	@echo "✅ Test batch image built"

local-batch-deploy-upload:
	@echo "🔨 Building upload batch image..."
	docker build -f apps/backend/Dockerfile.batch.local \
		-t app-project-app-batch:upload ./apps/backend
	@echo "✅ Upload batch image built"

local-batch-deploy-batch5:
	@echo "🔨 Building batch5 image..."
	docker build -f apps/backend/Dockerfile.batch.local \
		-t app-project-app-batch:batch5 ./apps/backend
	@echo "✅ Batch5 image built"

local-batch-deploy-all: local-batch-deploy-test local-batch-deploy-upload local-batch-deploy-batch5
	@echo "✅ All batch images deployed to LocalStack"

# LocalStack インフラストラクチャデプロイ
local-infra-init:
	@echo "🔧 Initializing LocalStack Terraform..."
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest init

local-infra-plan:
	@echo "📋 Planning LocalStack infrastructure..."
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest plan \
		-var="localstack_endpoint=http://host.docker.internal:4566"

local-infra-deploy:
	@echo "🚀 Deploying LocalStack infrastructure..."
	@docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest init
	@docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest apply -auto-approve \
		-var="localstack_endpoint=http://host.docker.internal:4566"

local-infra-destroy:
	@echo "🗑️ Destroying LocalStack infrastructure..."
	docker run --rm -i \
		-v $(PWD):/workspace \
		-w /workspace/terraform/localstack \
		-e AWS_ENDPOINT_URL=http://host.docker.internal:4566 \
		hashicorp/terraform:latest destroy -auto-approve \
		-var="localstack_endpoint=http://host.docker.internal:4566"

# 統合デプロイコマンド
local-deploy-all: local-batch-deploy-all local-lambda-build local-infra-deploy
	@echo "✅ All LocalStack resources deployed successfully!"

# 完全なローカル環境セットアップ
local-setup: local-up local-batch-deploy-all local-lambda-build local-infra-deploy
	@echo "🎉 Complete LocalStack environment setup finished!"
	@echo "📋 Available services:"
	@echo "  - Step Functions: make local-stepfunc-list"
	@echo "  - SQS Queues: make local-sqs-list"
	@echo "  - Lambda Functions: make local-lambda-list"
	@echo "  - Batch Jobs: make local-batch-list-queues"

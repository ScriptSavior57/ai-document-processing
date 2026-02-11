# Running the Project — Detailed Guide

This document describes how to run the backend, frontend, and infrastructure locally and in typical development environments.

Prerequisites
---------------
- Git
- Docker & Docker Compose (optional for containerized dev)
- Python 3.12 and Poetry (backend)
- Node.js 20+ and npm (frontend)
- Terraform (for infra provisioning)
- MySQL (or Dockerized MySQL for local development)
- Optional: AWS CLI / Azure CLI for cloud interactions

Repository layout (quick)
-------------------------
- `apps/backend/` — FastAPI backend (Python/Poetry)
- `apps/frontend/` — Next.js frontend (TypeScript)
- `terraform/` — Infrastructure code for AWS & Azure
- `deployment/` — deployment examples and scripts

1) Backend — Local Development
--------------------------------

Step A: Prepare environment

```bash
cd apps/backend
cp .env.api.example .env
# Edit .env: set MYSQL_*, AWS_*, SECRET_KEY, and Azure Document Intelligence settings if used
```

Essential `.env` values (examples)

```
MYSQL_DATABASE=app_database
MYSQL_USER=user
MYSQL_PASSWORD=pass
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
SECRET_KEY=your_jwt_secret
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_S3_BUCKET_PDF_FILES=your-pdf-files-bucket
AWS_S3_BUCKET_STRUCTURED_DATA=your-structured-data-bucket
AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=https://<your-resource>.cognitiveservices.azure.com/
AZURE_DOCUMENT_INTELLIGENCE_KEY=your_key
```

Step B: Install & run

```bash
# From repo root
cd apps/backend
poetry install
# ensure MySQL is running and accessible
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload --port 8000
```

Verify: Open `http://127.0.0.1:8000/docs` to access Swagger UI.

2) Frontend — Local Development
----------------------------------

```bash
cd apps/frontend
npm install
# Copy env example if needed
cp .env.example .env.local
npm run dev
```

Visit `http://localhost:3000`.

3) Docker Compose — Full Local Stack
-------------------------------------
The repo includes `docker-compose.dev.yml` at project root and in `apps/backend`.

```bash
# From repo root
docker compose -f docker-compose.dev.yml up --build
```

This brings up backend, frontend, and database if configured in the compose file.

4) Terraform — Provisioning Cloud Resources
--------------------------------------------

Set credentials in environment or provider config, then run:

```bash
cd terraform/envs/dev
terraform init
terraform plan
terraform apply
```

Note: Terraform configs may reference environment-specific variables. Use `terraform.tfvars` or env vars.

5) Azure Document Intelligence
------------------------------
- To use OCR/document analysis, create an Azure Cognitive Services account with Form Recognizer (Document Intelligence).
- Provide endpoint and key in backend envs (`AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT`, `AZURE_DOCUMENT_INTELLIGENCE_KEY`).

6) Running Batch Jobs & Step Functions
--------------------------------------
- Batch job definitions and Step Functions workflows are included in Terraform modules and `apps/backend/batch/`.
- For local testing, run batch scripts directly (check `apps/backend/batch`), or deploy Batch/Step Functions in AWS.

7) Testing & Linting
---------------------
- Backend tests (pytest):
  ```bash
  cd apps/backend
  poetry run pytest
  ```
- Frontend lint: `cd apps/frontend && npm run lint`

8) Troubleshooting
-------------------
- Database connection errors: confirm `MYSQL_*` envs and database is reachable.
- Azure errors: verify endpoint and key, and ensure service region matches.
- S3 upload problems: check AWS credentials and bucket names.

9) Recommended Dev Workflow
---------------------------
- Use `develop` branch for active development and create feature branches.
- Run tests locally before PRs; CI will run tests and builds.
- Use `.env.example` and keep secrets out of repo.

10) Useful Commands
-------------------

```bash
# Run backend server
cd apps/backend
poetry run uvicorn app.main:app --reload --port 8000

# Run frontend
cd apps/frontend
npm run dev

# Run tests
cd apps/backend
poetry run pytest
```

11) Next Steps for Production
----------------------------
- Add CI/CD workflows for deployments (example CI added in `.github/workflows/ci.yml`).
- Configure Terraform remote state and secure access to cloud provider credentials.

If you want, I can create a `docker-compose` override for quick local dev, or a sample `terraform.tfvars.example`. Tell me which you prefer.
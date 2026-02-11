# Document Analysis & Visualization Platform

This repository provides a full-stack platform to ingest PDF documents, extract structured information using cloud document intelligence, and visualize extracted entities in an interactive canvas UI.

## Project Overview

- Backend: FastAPI (Python 3.12), SQLAlchemy 2.0, Alembic, JWT auth
- Frontend: Next.js (App Router) + TypeScript, React 18, Konva for canvas rendering
- Document Intelligence: Azure Form Recognizer (Document Analysis)
- Storage: AWS S3 (boto3) and Azure Blob Storage supported
- Infrastructure: Terraform (AWS & Azure modules), Docker, docker-compose

No local ML model training or inference is included; OCR and document analysis are performed via Azure Document Intelligence.

## Architecture (High Level)

- Clean architecture pattern in backend: `domain` → `application` → `infrastructure`
- Backend exposes REST API under `/api/v1` with JWT-based authentication
- Frontend consumes backend APIs and renders diagrams using `react-konva`
- Asynchronous processing supported via AWS Batch / Step Functions (or direct Azure calls)
- Infrastructure provisioning via Terraform modules for AWS (VPC, ECS, RDS, S3, ALB) and Azure (Document Intelligence)

## Key Components

- `apps/backend/` — FastAPI app, batch jobs, Dockerfiles, `pyproject.toml`, tests
- `apps/frontend/` — Next.js app, components, `package.json`
- `apps/backend/app/infrastructure/azure_intelligence/` — Azure Form Recognizer client implementation
- `terraform/` — IaC modules and environment configs
- `deployment/`, `production-deploy-test/` — deployment scripts and examples

## Data Flow (Typical)

1. User uploads PDF via frontend.
2. Backend stores file (S3/Azure Blob) and enqueues processing or calls Azure Document Intelligence.
3. Azure returns structured OCR/text and bounding boxes.
4. Backend persists structured entities to MySQL and stores analysis outputs.
5. Frontend loads drawing data and overlays annotations on canvas.

## Authentication & Security

- JWT tokens are used for API authentication; secret and algorithm come from environment variables
- Secrets should be provided via environment or secret manager (no real secrets in repo)
- `.env.example` files provide placeholders; `.env` is excluded via `.gitignore`

## How to Run (Developer Quickstart)

Backend (local):

```bash
cd apps/backend
cp .env.api.example .env
# Edit .env with local DB and cloud credentials
poetry install
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload --port 8000
```

Frontend (local):

```bash
cd apps/frontend
npm install
npm run dev
```

Docker (dev):

```bash
docker compose -f docker-compose.dev.yml up --build
```

Terraform (example):

```bash
cd terraform/envs/dev
terraform init
terraform apply
```

## Machine Learning / AI

- The project uses Azure Document Intelligence (Form Recognizer) for OCR and document analysis (`azure-ai-formrecognizer`).
- There are no local ML models (no TensorFlow/PyTorch/Transformers). If you need an on-premise fallback, consider integrating Tesseract or Hugging Face OCR models as an optional pipeline.

## Recommendations Before Public Release

- Run a git-history secret scan (BFG or `git-filter-repo`) to remove any historical secrets
- Add `LICENSE` and `CONTRIBUTING.md`
- Add CI: tests, linting, and secret scanning (GitHub Actions)
- Provide `terraform.tfvars.example` and ensure remote state references are generic/placeholders

## Where to Look (Important Files)

- Backend entry: `apps/backend/app/main.py`
- Backend config: `apps/backend/app/core/config.py`
- Azure OCR client: `apps/backend/app/infrastructure/azure_intelligence/azure_intelligence_pdf_ocr_impl.py`
- Frontend root: `apps/frontend/`
- Terraform modules: `terraform/modules/aws/` and `terraform/modules/azure/`

## Support & Contribution

If you want me to:
- create a data-flow diagram
- add a local OCR fallback implementation
- prepare CI workflows and a publishing checklist

tell me which item to prioritize and I will implement it.

---



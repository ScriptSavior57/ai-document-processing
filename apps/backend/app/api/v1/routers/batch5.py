import logging

import boto3
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.batch_dtos import (
    Batch5StartRequest,
    Batch5StartResponse,
    BatchStatusResponse,
)
from app.core.config import get_config
from app.shared.types.enums import UserRole

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/batch", tags=["batch"])

config = get_config()

batch_client = boto3.client(
    "batch",
    region_name=config.aws.region,
    aws_access_key_id=config.aws.access_key_id,
    aws_secret_access_key=config.aws.secret_access_key
)

@router.post("/start", response_model=Batch5StartResponse)
def start_batch(
    request: Batch5StartRequest,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
):
    if isinstance(user, JSONResponse):
        return user
    try:
        response = batch_client.submit_job(
            jobName="run-job",
            jobQueue=config.aws.batch5_job_queue,
            jobDefinition=config.aws.batch5_job_definition,
            parameters={
                "job_id": request.job_id,
                "generation_id": request.generation_id,
            }
        )
        job_id = response["jobId"]
        logger.info(f"Batch job started: {job_id}")
        return Batch5StartResponse(job_id=job_id, container="db-importer", status="submitted")
    except Exception as e:
        logger.error(f"Failed to submit batch job: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to submit batch job: {str(e)}")

@router.get("/status/{job_id}", response_model=BatchStatusResponse)
def get_batch_status(job_id: str):
    try:
        response = batch_client.describe_jobs(jobs=[job_id])
        jobs = response.get("jobs", [])
        if not jobs:
            raise HTTPException(status_code=404, detail=f"No job found with ID {job_id}")
        job = jobs[0]
        return BatchStatusResponse(job_id=job_id, status=job["status"], container="db-importer")
    except Exception as e:
        logger.error(f"Failed to get batch job status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get batch job status: {str(e)}")

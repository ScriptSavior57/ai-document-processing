import logging
import os
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.v1.middlewares.auth_middleware import require_roles
from app.infrastructure.external.step_function_client import StepFunctionClient
from app.shared.types.enums import UserRole

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/step-functions", tags=["step-functions"])

# Request models
class StartExecutionRequest(BaseModel):
    job_id: str
    generation_id: str
    input_data: Optional[Dict[str, Any]] = {}

class StartExecutionResponse(BaseModel):
    execution_arn: str
    start_date: datetime
    status: str = "RUNNING"

class ExecutionStatusResponse(BaseModel):
    execution_arn: str
    status: str
    start_date: datetime
    stop_date: Optional[datetime] = None
    input: Optional[str] = None
    output: Optional[str] = None

# Step Functions client instance
step_function_client = StepFunctionClient()

# Get state machine ARN/name
STATE_MACHINE_NAME = os.getenv("STEP_FUNCTION_NAME", "file-processing-pipeline")

@router.post("/start-execution", response_model=StartExecutionResponse)
async def start_execution(
    request: StartExecutionRequest,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
):
    """
    Start a new Step Functions execution for file processing pipeline
    """
    try:
        # Generate execution name (for uniqueness)
        execution_name = f"{request.job_id}-{request.generation_id}-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

        # Prepare input data
        input_data = {
            "job_id": request.job_id,
            "generation_id": request.generation_id,
            "user_id": user.id,
            **request.input_data
        }

        logger.info(f"Starting Step Functions execution for job: {request.job_id}, generation: {request.generation_id}")

        # Execute Step Functions
        response = step_function_client.start_execution(
            state_machine_arn=STATE_MACHINE_NAME,
            input_data=input_data,
            execution_name=execution_name
        )

        return StartExecutionResponse(
            execution_arn=response["executionArn"],
            start_date=response["startDate"],
            status="RUNNING"
        )

    except Exception as e:
        logger.error(f"Error starting Step Functions execution: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start execution: {str(e)}")

@router.get("/execution-status/{execution_arn:path}", response_model=ExecutionStatusResponse)
async def get_execution_status(
    execution_arn: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
):
    """
    Get the status of a Step Functions execution
    """
    try:
        logger.info(f"Getting execution status for: {execution_arn}")

        # Get execution status
        response = step_function_client.describe_execution(execution_arn=execution_arn)

        return ExecutionStatusResponse(
            execution_arn=response["executionArn"],
            status=response["status"],
            start_date=response["startDate"],
            stop_date=response.get("stopDate"),
            input=response.get("input"),
            output=response.get("output")
        )

    except Exception as e:
        logger.error(f"Error getting execution status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get execution status: {str(e)}")

@router.post("/stop-execution/{execution_arn:path}")
async def stop_execution(
    execution_arn: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
):
    """
    Stop a running Step Functions execution
    """
    try:
        logger.info(f"Stopping execution: {execution_arn}")

        # Stop execution
        response = step_function_client.stop_execution(
            execution_arn=execution_arn,
            error="UserCancelled",
            cause=f"Stopped by user {user.id}"
        )

        return {
            "message": "Execution stopped successfully",
            "stop_date": response["stopDate"]
        }

    except Exception as e:
        logger.error(f"Error stopping execution: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to stop execution: {str(e)}")

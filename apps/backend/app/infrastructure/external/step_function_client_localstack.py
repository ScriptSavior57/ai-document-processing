import json
import logging
from typing import Any, Dict, Optional

import boto3
from botocore.exceptions import ClientError

from app.core.config import get_config
from app.domain.interfaces.step_function_client_interface import (
    StepFunctionClientInterface,
)

logger = logging.getLogger(__name__)


class StepFunctionClientLocalStack(StepFunctionClientInterface):
    """
    LocalStack implementation of Step Functions client.
    """

    def __init__(self):
        """Initialize LocalStack Step Functions client."""
        try:
            config = get_config()
            if config.environment == "local":
                self.client = boto3.client(
                    'stepfunctions',
                    region_name=config.aws.region,
                    endpoint_url=config.aws.endpoint_url,
                    aws_access_key_id="test",
                    aws_secret_access_key="test"
                )
                logger.info(f"StepFunctionClient initialized for LocalStack at {config.aws.endpoint_url}")
            else:
                self.client = boto3.client(
                    'stepfunctions',
                    region_name=config.aws.region,
                    aws_access_key_id=config.aws.access_key_id,
                    aws_secret_access_key=config.aws.secret_access_key
                )
        except Exception as e:
            logger.error(f"Error initializing LocalStack StepFunctionClient: {e}")
            raise ConnectionError(f"Failed to initialize LocalStack client: {e}")

    async def start_execution(
        self,
        state_machine_arn: str,
        execution_name: Optional[str],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Start execution in LocalStack."""
        try:
            # ARN adjustment for LocalStack
            if not state_machine_arn.startswith("arn:"):
                state_machine_arn = f"arn:aws:states:us-east-1:000000000000:stateMachine:{state_machine_arn}"

            logger.info(f"Starting LocalStack Step Functions execution: {state_machine_arn}")

            params = {
                "stateMachineArn": state_machine_arn,
                "input": json.dumps(input_data)
            }

            if execution_name:
                params["name"] = execution_name

            response = self.client.start_execution(**params)
            logger.info(f"LocalStack execution started: {response['executionArn']}")
            return response

        except ClientError as e:
            logger.error(f"LocalStack client error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in LocalStack execution: {e}")
            raise

    async def describe_execution(self, execution_arn: str) -> Dict[str, Any]:
        """Describe execution in LocalStack."""
        try:
            logger.info(f"Describing LocalStack execution: {execution_arn}")
            response = self.client.describe_execution(executionArn=execution_arn)
            logger.info(f"LocalStack execution status: {response['status']}")
            return response
        except ClientError as e:
            logger.error(f"LocalStack client error: {e}")
            raise

    async def stop_execution(
        self,
        execution_arn: str,
        error: Optional[str] = None,
        cause: Optional[str] = None
    ) -> Dict[str, Any]:
        """Stop execution in LocalStack."""
        try:
            logger.info(f"Stopping LocalStack execution: {execution_arn}")
            params = {"executionArn": execution_arn}

            if error:
                params["error"] = error
            if cause:
                params["cause"] = cause

            response = self.client.stop_execution(**params)
            logger.info("LocalStack execution stopped successfully")
            return response
        except ClientError as e:
            logger.error(f"LocalStack client error: {e}")
            raise

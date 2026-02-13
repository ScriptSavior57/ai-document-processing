import json
import logging
from typing import Optional

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

from app.core.config import get_config

load_dotenv()
logger = logging.getLogger(__name__)

class StepFunctionClient:
    """
    A client class to interact with AWS Step Functions service.
    Encapsulates the logic for starting and managing state machine executions.
    """
    def __init__(self, region_name: str = None):
        """
        Initializes the StepFunctionClient.

        Args:
            region_name (str, optional): The AWS region to connect to.
                                         If None, boto3 will use the region
                                         configured in environment variables (AWS_REGION)
                                         or AWS credentials file.
        """
        try:
            # Determine LocalStack environment
            config = get_config()
            self.is_local = config.environment == "local"

            if config.environment == "local":
                # LocalStack configuration
                self.stepfunctions_client = boto3.client(
                    'stepfunctions',
                    region_name=config.aws.region,
                    endpoint_url=config.aws.endpoint_url,
                    aws_access_key_id=config.aws.access_key_id,
                    aws_secret_access_key=config.aws.secret_access_key
                )
                logger.info("StepFunctionClient initialized for LocalStack")

            else:
                # AWS configuration
                print("-------------")
                self.stepfunctions_client = boto3.client(
                    'stepfunctions',
                    region_name=config.aws.region,
                    aws_access_key_id=config.aws.access_key_id,
                    aws_secret_access_key=config.aws.secret_access_key
                )
                logger.info(f"StepFunctionClient initialized for AWS region: {self.stepfunctions_client.meta.region_name}")

        except ClientError as e:
            logger.error(f"Error initializing StepFunctionClient: {e}", exc_info=True)
            raise ConnectionError(f"Failed to initialize StepFunctionClient: {e}")

    def start_execution(self, state_machine_arn: str, input_data: dict, execution_name: Optional[str] = None) -> dict:
        """
        Starts a Step Functions state machine execution.

        Args:
            state_machine_arn (str): The ARN of the state machine to execute.
                                     For LocalStack: arn:aws:states:us-east-1:000000000000:stateMachine:name
                                     For AWS: arn:aws:states:region:account:stateMachine:name
            input_data (dict): Input data for the state machine execution.
            execution_name (str, optional): Name for the execution. If not provided,
                                            Step Functions will generate a unique name.

        Returns:
            dict: The response from Step Functions including executionArn and startDate

        Raises:
            ClientError: If there's an issue with the AWS Step Functions API call.
            Exception: For other unexpected errors.
        """
        try:
            # ARN adjustment for LocalStack
            if self.is_local and not state_machine_arn.startswith("arn:"):
                # If only name is provided, generate ARN for LocalStack
                state_machine_arn = f"arn:aws:states:us-east-1:000000000000:stateMachine:{state_machine_arn}"

            logger.info(f"Starting Step Functions execution for state machine: {state_machine_arn}")

            params = {
                "stateMachineArn": state_machine_arn,
                "input": json.dumps(input_data)
            }

            if execution_name:
                params["name"] = execution_name

            response = self.stepfunctions_client.start_execution(**params)

            logger.info(f"Step Functions execution started successfully. Execution ARN: {response['executionArn']}")
            return response

        except ClientError as e:
            logger.error(f"AWS Client Error starting Step Functions execution: {e}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"An unexpected error occurred during Step Functions execution: {e}", exc_info=True)
            raise

    def describe_execution(self, execution_arn: str) -> dict:
        """
        Describes a Step Functions execution.

        Args:
            execution_arn (str): The ARN of the execution to describe.

        Returns:
            dict: The execution details including status, input, output, etc.

        Raises:
            ClientError: If there's an issue with the AWS Step Functions API call.
        """
        try:
            logger.info(f"Describing Step Functions execution: {execution_arn}")
            response = self.stepfunctions_client.describe_execution(
                executionArn=execution_arn
            )
            logger.info(f"Execution status: {response['status']}")
            return response
        except ClientError as e:
            logger.error(f"Error describing Step Functions execution: {e}", exc_info=True)
            raise

    def stop_execution(self, execution_arn: str, error: str = None, cause: str = None) -> dict:
        """
        Stops a Step Functions execution.

        Args:
            execution_arn (str): The ARN of the execution to stop.
            error (str, optional): Error code.
            cause (str, optional): A more detailed explanation of the cause.

        Returns:
            dict: The response from Step Functions including stopDate

        Raises:
            ClientError: If there's an issue with the AWS Step Functions API call.
        """
        try:
            logger.info(f"Stopping Step Functions execution: {execution_arn}")
            params = {"executionArn": execution_arn}

            if error:
                params["error"] = error
            if cause:
                params["cause"] = cause

            response = self.stepfunctions_client.stop_execution(**params)
            logger.info("Execution stopped successfully")
            return response
        except ClientError as e:
            logger.error(f"Error stopping Step Functions execution: {e}", exc_info=True)
            raise

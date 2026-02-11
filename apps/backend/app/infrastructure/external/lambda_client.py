# my_batch_api/app/aws_clients.py

import json
import logging
import os

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class LambdaClient:
    """
    A client class to interact with AWS Lambda service.
    Encapsulates the logic for invoking Lambda functions.
    """
    def __init__(self, region_name: str = None, aws_access_key_id :str=None,aws_secret_access_key:str=None):
        """
        Initializes the LambdaClient.

        Args:
            region_name (str, optional): The AWS region to connect to.
                                         If None, boto3 will use the region
                                         configured in environment variables (AWS_REGION)
                                         or AWS credentials file.
        NOTE: For production environments, it's highly recommended to use
              IAM roles assigned to the EC2 instance or ECS/EKS task
              running your backend, rather than hardcoding or explicitly
              passing AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY.
              boto3 automatically picks up credentials from IAM roles.
        """
        try:
            self.lambda_client = boto3.client('lambda', region_name=os.getenv("AWS_REGION"), aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"))
            logger.info(f"LambdaClient initialized for region: {self.lambda_client.meta.region_name}")
        except ClientError as e:
            logger.error(f"Error initializing LambdaClient: {e}", exc_info=True)
            raise ConnectionError(f"Failed to initialize LambdaClient: {e}")

    def invoke_function(self, function_name: str, payload: dict) -> dict:
        """
        Invokes an AWS Lambda function synchronously.

        Args:
            function_name (str): The name of the Lambda function to invoke.
            payload (dict): A dictionary to be passed as input to the Lambda function.
                            This will be serialized to JSON.

        Returns:
            dict: The response payload from the Lambda function.

        Raises:
            ClientError: If there's an issue with the AWS Lambda API call.
            json.JSONDecodeError: If the Lambda response payload is not valid JSON.
            Exception: For other unexpected errors.
        """
        try:
            logger.info(f"Invoking Lambda function: {function_name} with payload: {payload}")
            response = self.lambda_client.invoke(
                FunctionName=function_name,
                InvocationType='RequestResponse',
                Payload=json.dumps(payload)
            )

            # Read the payload from the response
            response_payload = json.loads(response['Payload'].read().decode('utf-8'))

            # Check for Lambda function errors (different from API call errors)
            if 'FunctionError' in response:
                logger.error(f"Lambda function '{function_name}' returned an error: {response_payload}")
                # You might want to raise a specific exception or return an error structure
                raise Exception(
                    f"Lambda function error: {response_payload.get('errorMessage', 'Unknown error')}"
                )

            logger.info(f"Lambda function '{function_name}' invoked successfully.")
            return response_payload

        except ClientError as e:
            logger.error(f"AWS Client Error invoking Lambda function '{function_name}': {e}", exc_info=True)
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode Lambda response payload for '{function_name}': {e}", exc_info=True)
            raise ValueError(f"Invalid JSON response from Lambda: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred during Lambda invocation for '{function_name}': {e}", exc_info=True)
            raise

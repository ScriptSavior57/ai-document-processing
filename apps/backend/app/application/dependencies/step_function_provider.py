from typing import Annotated

from fastapi import Depends

from app.core.config import Environment, get_config
from app.domain.interfaces.step_function_client_interface import (
    StepFunctionClientInterface,
)
from app.infrastructure.external.step_function_client_aws import StepFunctionClientAWS
from app.infrastructure.external.step_function_client_localstack import (
    StepFunctionClientLocalStack,
)


def get_step_function_client() -> StepFunctionClientInterface:
    """
    Provide Step Function client based on environment.
    Returns LocalStack client for local environment, AWS client for others.
    """
    config = get_config()

    if config.environment == Environment.LOCAL:
        return StepFunctionClientLocalStack()
    else:
        return StepFunctionClientAWS()


# Type alias for dependency injection
StepFunctionClientDep = Annotated[StepFunctionClientInterface, Depends(get_step_function_client)]

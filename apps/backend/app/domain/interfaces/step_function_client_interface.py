from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class StepFunctionClientInterface(ABC):
    """
    Interface for Step Functions client implementations.
    This allows for different implementations (LocalStack, AWS) to be used interchangeably.
    """

    @abstractmethod
    async def start_execution(
        self,
        state_machine_arn: str,
        execution_name: Optional[str],
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Start a Step Functions state machine execution.

        Args:
            state_machine_arn: The ARN of the state machine
            execution_name: Optional name for the execution
            input_data: Input data for the execution

        Returns:
            Response from Step Functions including executionArn
        """
        pass

    @abstractmethod
    async def describe_execution(self, execution_arn: str) -> Dict[str, Any]:
        """
        Get the status of a Step Functions execution.

        Args:
            execution_arn: The ARN of the execution

        Returns:
            Execution details including status
        """
        pass

    @abstractmethod
    async def stop_execution(
        self,
        execution_arn: str,
        error: Optional[str] = None,
        cause: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Stop a Step Functions execution.

        Args:
            execution_arn: The ARN of the execution
            error: Optional error code
            cause: Optional detailed cause

        Returns:
            Response from Step Functions
        """
        pass

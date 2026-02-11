"""User service interface in the domain layer."""

from abc import ABC, abstractmethod
from typing import Optional

from app.domain.models.user.user import UserModel


class IUserService(ABC):
    """Interface for user-related operations in the domain layer."""

    @abstractmethod
    async def generate_reset_token(self, email: str) -> Optional[str]:
        """
        Generate a password reset token for a user.

        Args:
            email: The user's email

        Returns:
            The reset token if user exists, None otherwise
        """
        pass

    @abstractmethod
    async def validate_reset_token(self, token: str) -> Optional[UserModel]:
        """
        Validate if a reset token is valid and not expired.

        Args:
            token: The reset token

        Returns:
            The user if the token is valid, None otherwise
        """
        pass

    @abstractmethod
    async def reset_password(self, token: str, new_password: str) -> bool:
        """
        Reset a user's password using a token.

        Args:
            token: The reset token
            new_password: The new password

        Returns:
            True if the password was reset successfully, False otherwise
        """
        pass

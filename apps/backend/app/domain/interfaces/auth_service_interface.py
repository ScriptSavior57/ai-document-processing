from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from app.domain.models.user_models import DomainUserResponseModel


class DomainAuthServiceInterface(ABC):
    """Domain service interface for authentication operations"""

    @abstractmethod
    async def authenticate_user(self, email: str, password: str) -> Optional[DomainUserResponseModel]:
        """
        Authenticate user with email and password

        Args:
            email: User's email address
            password: Plain text password

        Returns:
            User domain model if authentication successful, None otherwise
        """
        pass

    @abstractmethod
    def create_access_token(self, user: DomainUserResponseModel) -> str:
        """
        Create access token for authenticated user

        Args:
            user: Authenticated user domain model

        Returns:
            JWT access token string
        """
        pass

    @abstractmethod
    def verify_access_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify and decode access token

        Args:
            token: JWT access token string

        Returns:
            Token payload if valid, None otherwise
        """
        pass

    @abstractmethod
    async def get_user_from_token(self, token: str) -> Optional[DomainUserResponseModel]:
        """
        Get user from access token

        Args:
            token: JWT access token string

        Returns:
            User domain model if token is valid, None otherwise
        """
        pass

    @abstractmethod
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify if a plaintext password matches a hashed password

        Args:
            plain_password: Plain text password
            hashed_password: Hashed password from database

        Returns:
            True if passwords match, False otherwise
        """
        pass

    @abstractmethod
    def hash_password(self, password: str) -> str:
        """
        Hash a plaintext password

        Args:
            password: Plain text password

        Returns:
            Hashed password string
        """
        pass

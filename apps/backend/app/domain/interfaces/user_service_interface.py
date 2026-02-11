from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from uuid import UUID

from app.domain.models.user_models import (
    DomainUserCreateModel,
    DomainUserResponseModel,
    DomainUserUpdateModel,
)


class DomainUserServiceInterface(ABC):
    """Interface for domain user service operations"""

    @abstractmethod
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        pass

    @abstractmethod
    def hash(self, plain_text: str) -> str:
        """Hash password"""
        pass

    @abstractmethod
    def get_by_email(self, email: str, expand: bool = False) -> Optional[DomainUserResponseModel]:
        """Get user by email with optional job expansion"""
        pass

    @abstractmethod
    def verify_credential(self, user_id: UUID, password: str) -> bool:
        """Verify user credentials"""
        pass

    @abstractmethod
    def get_user(self, user_id: UUID, include_deleted: bool = False, expand: bool = False) -> Optional[DomainUserResponseModel]:
        """Get user by ID with optional job expansion"""
        pass

    @abstractmethod
    def get_users(
        self, limit: int, offset: int, search: Optional[str] = None,
        sortBy: Optional[List[str]] = None, deleted: bool = False, expand: bool = False,
        roles: Optional[List[str]] = None
    ) -> Tuple[List[DomainUserResponseModel], int]:
        """Get users with pagination and optional job expansion"""
        pass

    @abstractmethod
    def create_user(
        self, model: DomainUserCreateModel
    ) -> DomainUserResponseModel:
        """Create a new user"""
        pass

    @abstractmethod
    def update_user(
        self, user_id: str, model: DomainUserUpdateModel
    ) -> DomainUserResponseModel:
        """Update an existing user"""
        pass

    @abstractmethod
    def delete_user(self, user_id: str) -> None:
        """Delete a user"""
        pass

    @abstractmethod
    def soft_delete_user(self, user_id: str) -> None:
        """Soft delete a user"""
        pass

    @abstractmethod
    def update_password(self, user_id: UUID, new_password: str) -> DomainUserResponseModel:
        """Update user password"""
        pass

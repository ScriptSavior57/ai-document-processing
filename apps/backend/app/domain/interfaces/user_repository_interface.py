from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from uuid import UUID

from app.domain.models.user_models import (
    DomainUserCreateModel,
    DomainUserResponseModel,
    DomainUserUpdateModel,
)
from app.shared.types.enums import UserRole


class UserRepositoryInterface(ABC):
    """Interface for user repository operations"""

    @abstractmethod
    def get_by_email(self, email: str, expand: bool = False) -> Optional[DomainUserResponseModel]:
        """
        Get a user by email address

        Args:
            email: Email address to search for
            expand: Whether to include expanded job details

        Returns:
            Domain model or None if not found
        """
        pass

    @abstractmethod
    def get_users(
        self, limit: int, offset: int, search: Optional[str] = None,
        sortBy: Optional[List[str]] = None, deleted: bool = False, expand: bool = False,
        roles: Optional[List[str]] = None
    ) -> Tuple[List[DomainUserResponseModel], int]:
        """
        Get users with pagination

        Args:
            limit: Maximum number of users to return
            offset: Number of users to skip
            search: Optional search string to filter by first name, last name, or email
            sortBy: Optional list of sort criteria
            deleted: Whether to include deleted users
            expand: Whether to include expanded job details
            roles: Optional list of roles to filter by

        Returns:
            Tuple of (list of domain models, total count)
        """
        pass

    @abstractmethod
    def get_user(self, user_id: UUID, include_deleted: bool = False, expand: bool = False) -> Optional[DomainUserResponseModel]:
        """
        Get a user by ID

        Args:
            user_id: ID of the user to retrieve
            include_deleted: Whether to include soft-deleted users
            expand: Whether to include expanded job details

        Returns:
            Domain model or None if not found
        """
        pass

    @abstractmethod
    def create_user(
        self, user_data: DomainUserCreateModel
    ) -> DomainUserResponseModel:
        """
        Create a new user

        Args:
            user_data: Domain model with user creation data

        Returns:
            Created user as domain model
        """
        pass

    @abstractmethod
    def update_user(
        self, user_id: str, user_data: DomainUserUpdateModel
    ) -> DomainUserResponseModel:
        """
        Update an existing user

        Args:
            user_id: ID of the user to update
            user_data: Domain model with user update data

        Returns:
            Updated user as domain model
        """
        pass

    @abstractmethod
    def delete_user(self, user_id: str) -> None:
        """
        Hard delete a user

        Args:
            user_id: ID of the user to delete
        """
        pass

    @abstractmethod
    def soft_delete_user(self, user_id: str) -> bool:
        """
        Soft delete a user by setting its deleted_at timestamp

        Args:
            user_id: ID of the user to soft delete

        Returns:
            True if soft deletion was successful, False if user not found
        """
        pass

    @abstractmethod
    def update_password(
        self, user_id: UUID, new_password_hashed: str
    ) -> DomainUserResponseModel:
        """
        Update user password

        Args:
            user_id: ID of the user
            new_password_hashed: New hashed password

        Returns:
            Updated user as domain model
        """
        pass

    @abstractmethod
    def update_user_role(self, user_id: str, new_role: UserRole) -> None:
        """
        Update a user's role.

        Args:
            user_id: ID of the user
            new_role: New role for the user

        Raises:
            ValueError: If user not found
        """
        pass

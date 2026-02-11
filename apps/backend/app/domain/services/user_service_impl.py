"""User service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple
from uuid import UUID

from passlib.context import CryptContext

from app.domain.interfaces.user_repository_interface import UserRepositoryInterface
from app.domain.interfaces.user_service_interface import DomainUserServiceInterface
from app.domain.models.user_models import (
    DomainUserCreateModel,
    DomainUserResponseModel,
    DomainUserUpdateModel,
)

logger = logging.getLogger(__name__)


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class DomainUserServiceImpl(DomainUserServiceInterface):

    def __init__(self, user_repository: UserRepositoryInterface):
        self._repository = user_repository

    def get_by_email(self, email: str, expand: bool = False) -> DomainUserResponseModel:
        user = self._repository.get_by_email(email, expand)
        if user is None:
            return None
        return user

    def verify_credential(self, user_id: UUID, password: str) -> bool:
        user = self.get_user(user_id)
        if user is None or password is None:
            return False
        return pwd_context.verify(password, user.password)

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    def hash(self, plain_text: str) -> str:
        return pwd_context.hash(plain_text)

    def get_users(
        self, limit: int, offset: int, search: Optional[str] = None,
        sortBy: Optional[List[str]] = None, deleted: bool = False, expand: bool = False,
        roles: Optional[List[str]] = None
    ) -> Tuple[List[DomainUserResponseModel], int]:
        users, total_count = self._repository.get_users(limit, offset, search, sortBy, deleted, expand, roles)
        return users, total_count

    def get_user(self, user_id: UUID, include_deleted: bool = False, expand: bool = False) -> DomainUserResponseModel:
        user = self._repository.get_user(user_id, include_deleted, expand)
        if user is None:
            raise ValueError("User not found")
        return user

    def create_user(
        self, model: DomainUserCreateModel
    ) -> DomainUserResponseModel:
        # Clone the model to avoid modifying the original
        model_copy = DomainUserCreateModel(**model.dict())

        # Hash the password before creating the user
        model_copy.password = self.hash(model_copy.password)

        # Create user using repository directly with domain model
        return self._repository.create_user(model_copy)

    def update_user(
        self, user_id: str, model: DomainUserUpdateModel
    ) -> DomainUserResponseModel:
        # Clone the model to avoid modifying the original
        model_copy = DomainUserUpdateModel(**model.dict())

        # Hash the password if provided
        if model_copy.password:
            model_copy.password = self.hash(model_copy.password)

        # Update user using repository directly with domain model
        return self._repository.update_user(user_id, model_copy)

    def delete_user(self, user_id: str) -> None:
        self._repository.delete_user(user_id)

    def soft_delete_user(self, user_id: str) -> None:
        """
        Soft delete a user by setting its deleted_at timestamp.

        Args:
            user_id: ID of the user to soft delete

        Raises:
            ValueError: If user not found
        """
        success = self._repository.soft_delete_user(user_id)
        if not success:
            raise ValueError(f"User with ID {user_id} not found")

    def update_password(self, user_id: UUID, new_password: str) -> DomainUserResponseModel:
        """Update a user's password"""
        hashed_password = self.hash(new_password)
        return self._repository.update_password(user_id, hashed_password)

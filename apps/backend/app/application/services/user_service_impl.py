import logging
from typing import List, Optional

from app.application.dtos.user_dtos import (
    ApplicationUserCreateRequestDto,
    ApplicationUserExpandResponseDto,
    ApplicationUserPaginationResponseDto,
    ApplicationUserUpdateRequestDto,
)
from app.application.mappers.user_mapper import UserMapper
from app.domain.services.user_service_impl import DomainUserServiceImpl
from app.infrastructure.repositories.user_repository_impl import UserRepositoryImpl

logger = logging.getLogger(__name__)


class UserServiceInterface:
    # User CRUD
    def create_user(
        self, user: ApplicationUserCreateRequestDto
    ) -> ApplicationUserExpandResponseDto:
        pass

    def update_user(
        self, user_id: str, user: ApplicationUserUpdateRequestDto
    ) -> ApplicationUserExpandResponseDto:
        pass

    def delete_user(self, user_id: str) -> None:
        pass

    def get_user(self, user_id: str, include_deleted: bool = False, expand: bool = False) -> ApplicationUserExpandResponseDto:
        pass

    def get_users(
        self, page: int = 1, countPerPage: int = 1000, search: Optional[str] = None,
        sortBy: Optional[str] = None, expand: bool = False, deleted: bool = False,
        roles: Optional[List[str]] = None
    ) -> ApplicationUserPaginationResponseDto:
        pass

    # AUTH
    def user_by_email(self, email: str, expand: bool = False) -> ApplicationUserExpandResponseDto:
        pass

    def verify_password(self, password: str, hashed_password: str) -> bool:
        pass

    def verify_user_credentials(self, email: str, password: str) -> bool:
        """Verify user credentials without exposing password hash"""
        pass

    def update_user_password(self, user_id: str, new_password: str) -> None:
        """Update a user's password"""
        pass

    def soft_delete_user(self, user_id: str) -> None:
        """Soft delete a user by setting its deleted_at timestamp."""
        pass


class ApplicationUserServiceImpl(UserServiceInterface):

    def __init__(self, domain_user_service: DomainUserServiceImpl = None, db_session = None):
        """
        Initialize the user service implementation.

        Args:
            domain_user_service: Optional domain user service implementation
            db_session: Required database session to use
        """
        if domain_user_service:
            self._domain_service = domain_user_service
        else:
            # Require db_session to prevent connection leaks
            if db_session is None:
                raise ValueError("db_session is required")

            logger.debug("Creating UserRepositoryImpl with provided session")
            user_repository = UserRepositoryImpl(db_session)
            self._domain_service = DomainUserServiceImpl(user_repository)

    def user_by_email(self, email: str, expand: bool = False) -> ApplicationUserExpandResponseDto:
        # Domain service now returns domain model
        domain_user = self._domain_service.get_by_email(email, expand)
        if not domain_user:
            return None
        # Convert domain model to DTO
        return UserMapper.to_application_user_response_dto(domain_user)

    # def verify_password(self, password: str, hashed_password: str) -> bool:
    #     return self._domain_service.verify(password, hashed_password)

    def get_users(
        self, page: int = 1, countPerPage: int = 1000, search: Optional[str] = None,
        sortBy: Optional[str] = None, expand: bool = False, deleted: bool = False,
        roles: Optional[List[str]] = None
    ) -> ApplicationUserPaginationResponseDto:
        # Calculate offset from page and countPerPage
        offset = (page - 1) * countPerPage
        limit = countPerPage

        # Call domain service with limit and offset and expand parameter
        domain_users, total_count = self._domain_service.get_users(
            limit, offset, search, [sortBy] if sortBy else None, deleted, expand, roles
        )

        # Use mapper's to_paginated_response method which handles conversion and pagination
        return UserMapper.to_paginated_response(
            items=domain_users,
            page=page,
            count_per_page=countPerPage,
            total_count=total_count,
            expand=expand
        )

    def get_user(self, user_id: str, include_deleted: bool = False, expand: bool = False) -> ApplicationUserExpandResponseDto:
        domain_user = self._domain_service.get_user(user_id, include_deleted, expand)
        if not domain_user:
            raise ValueError("User not found")
        return UserMapper.to_application_user_response_dto(domain_user)

    def create_user(
        self, payload: ApplicationUserCreateRequestDto
    ) -> ApplicationUserExpandResponseDto:
        domain_model = UserMapper.to_domain_user_create_model(payload)
        domain_user = self._domain_service.create_user(domain_model)
        return UserMapper.to_application_user_response_dto(domain_user)

    def update_user(
        self, user_id: str, payload: ApplicationUserUpdateRequestDto
    ) -> ApplicationUserExpandResponseDto:
        domain_model = UserMapper.to_domain_user_update_model(payload)
        domain_user = self._domain_service.update_user(user_id, domain_model)
        return UserMapper.to_application_user_response_dto(domain_user)

    def delete_user(self, user_id: str) -> None:
        self._domain_service.delete_user(user_id)

    def soft_delete_user(self, user_id: str) -> None:
        """Soft delete a user by setting its deleted_at timestamp."""
        try:
            self._domain_service.soft_delete_user(user_id)
        except ValueError as e:
            raise ValueError(f"Error soft deleting user: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error soft deleting user: {str(e)}")

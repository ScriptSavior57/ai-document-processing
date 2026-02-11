"""User domain model to DTO mapper."""

from typing import List

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.user_dtos import (
    ApplicationUserCreateRequestDto,
    ApplicationUserExpandResponseDto,
    ApplicationUserPaginationResponseDto,
    ApplicationUserResponseDto,
    ApplicationUserUpdateRequestDto,
)
from app.domain.models.user_models import (
    DomainUserCreateModel,
    DomainUserResponseModel,
    DomainUserUpdateModel,
)


class UserMapper:
    """Mapper class for converting between User domain model and DTOs."""

    @staticmethod
    def to_domain_user_create_model(
        dto: ApplicationUserCreateRequestDto,
    ) -> DomainUserCreateModel:
        # Basic model fields
        model_dict = {
            "first_name": dto.firstName,
            "last_name": dto.lastName,
            "email_address": dto.emailAddress,
            "password": dto.password,
            "role": dto.role,
        }

        # Add job_ids if it's defined
        if hasattr(dto, 'jobIds'):
            model_dict["job_ids"] = dto.jobIds

        return DomainUserCreateModel(**model_dict)

    @staticmethod
    def to_domain_user_update_model(
        dto: ApplicationUserUpdateRequestDto,
    ) -> DomainUserUpdateModel:
        """Convert DTO to domain update model"""
        return DomainUserUpdateModel(
            first_name=dto.firstName,
            last_name=dto.lastName,
            email_address=dto.emailAddress,
            password=dto.password,
            role=dto.role,
            job_ids=dto.jobIds if hasattr(dto, 'jobIds') else None,
        )

    @staticmethod
    def to_application_user_response_dto(user: DomainUserResponseModel) -> ApplicationUserExpandResponseDto:
        """Convert domain user model to application response DTO with optional job expansion"""
        # Convert job details from domain model to DTO if available
        jobs_list = []
        if user.jobs:
            from app.application.dtos.job_dtos import (
                ApplicationJobSimpleResponseDto,
            )
            jobs_list = [
                ApplicationJobSimpleResponseDto(
                    id=job.id,
                    name=job.name
                )
                for job in user.jobs
            ]

        return ApplicationUserExpandResponseDto(
            id=user.id,
            firstName=user.first_name,
            lastName=user.last_name,
            emailAddress=user.email_address,
            role=user.role,
            jobIds=user.job_ids,
            createdAt=user.created_at,
            updatedAt=user.updated_at,
            deletedAt=user.deleted_at,
            jobs=jobs_list
        )

    @staticmethod
    def to_paginated_response(
        items: List[DomainUserResponseModel],
        page: int,
        count_per_page: int,
        total_count: int,
        expand: bool = False
    ) -> ApplicationUserPaginationResponseDto:
        """Create a paginated response from a list of domain models"""
        # Convert domain models to DTOs
        user_dtos = []
        for user in items:
            if expand:
                # Convert job details from domain model to DTO
                jobs_list = []
                if user.jobs:
                    from app.application.dtos.job_dtos import (
                        ApplicationJobSimpleResponseDto,
                    )
                    jobs_list = [
                        ApplicationJobSimpleResponseDto(
                            id=job.id,
                            name=job.name
                        )
                        for job in user.jobs
                    ]

                # Use expanded DTO with actual jobs data
                user_dto = ApplicationUserExpandResponseDto(
                    id=user.id,
                    firstName=user.first_name,
                    lastName=user.last_name,
                    emailAddress=user.email_address,
                    role=user.role,
                    jobIds=user.job_ids,
                    createdAt=user.created_at,
                    updatedAt=user.updated_at,
                    deletedAt=user.deleted_at,
                    jobs=jobs_list  # Include actual job data
                )
            else:
                # Use standard DTO
                user_dto = ApplicationUserResponseDto(
                    id=user.id,
                    firstName=user.first_name,
                    lastName=user.last_name,
                    emailAddress=user.email_address,
                    role=user.role,
                    jobIds=user.job_ids,
                    createdAt=user.created_at,
                    updatedAt=user.updated_at,
                    deletedAt=user.deleted_at,
                )
            user_dtos.append(user_dto)

        # Calculate total pages
        total_pages = (total_count + count_per_page - 1) // count_per_page if count_per_page > 0 else 0

        # Create metadata
        meta = ApplicationPaginationMetaDto(
            page=page,
            countPerPage=count_per_page,
            totalPages=total_pages,
            totalCount=total_count
        )

        # Return paginated response
        return ApplicationUserPaginationResponseDto(
            meta=meta,
            items=user_dtos
        )

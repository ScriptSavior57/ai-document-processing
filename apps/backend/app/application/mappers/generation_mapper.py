"""Generation domain model to DTO mapper."""

from typing import Dict, List, Optional

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.generation_dtos import (
    ApplicationGenerationCreateRequestDto,
    ApplicationGenerationFilterDto,
    ApplicationGenerationPaginationResponseDto,
    ApplicationGenerationResponseDto,
    ApplicationGenerationUpdateRequestDto,
)
from app.domain.models.generation_models import (
    DomainGenerationCreateModel,
    DomainGenerationFilterModel,
    DomainGenerationResponseModel,
    DomainGenerationUpdateModel,
)


class GenerationMapper:
    """Mapper class for converting between Generation domain model and DTOs."""

    @staticmethod
    def to_domain_generation_create_model(
        dto: ApplicationGenerationCreateRequestDto,
    ) -> DomainGenerationCreateModel:
        """Convert create DTO to domain create model"""
        return DomainGenerationCreateModel(
            job_id=dto.jobId,
        )

    @staticmethod
    def to_domain_generation_update_model(
        dto: ApplicationGenerationUpdateRequestDto,
    ) -> DomainGenerationUpdateModel:
        """Convert update DTO to domain update model"""
        return DomainGenerationUpdateModel(
            job_id=dto.jobId,
        )

    @staticmethod
    def to_application_generation_response_dto(
        model: DomainGenerationResponseModel,
    ) -> ApplicationGenerationResponseDto:
        """Convert domain model to response DTO"""
        # Ensure IDs are strings with consistent formatting
        id_str = str(model.id) if model.id else None
        job_id_str = str(model.job_id) if model.job_id else None

        return ApplicationGenerationResponseDto(
            id=id_str,
            jobId=job_id_str,
            launched_at=model.launched_at,
            batch_1_status=model.batch_1_status,
            batch_1_updated_at=model.batch_1_updated_at,
            batch_2_status=model.batch_2_status,
            batch_2_updated_at=model.batch_2_updated_at,
            batch_3_status=model.batch_3_status,
            batch_3_updated_at=model.batch_3_updated_at,
            batch_4_status=model.batch_4_status,
            batch_4_updated_at=model.batch_4_updated_at,
            batch_5_status=model.batch_5_status,
            batch_5_updated_at=model.batch_5_updated_at,
            createdAt=model.created_at,
            updatedAt=model.updated_at,
            deletedAt=model.deleted_at,
        )

    @staticmethod
    def to_domain_generation_filter_model(
        dto: Optional[ApplicationGenerationFilterDto] = None,
        job_id: Optional[str] = None,
    ) -> DomainGenerationFilterModel:
        """Convert filter parameters to domain filter model"""
        if dto:
            return DomainGenerationFilterModel(
                job_id=dto.jobId,
            )
        return DomainGenerationFilterModel(
            job_id=job_id,
        )

    @staticmethod
    def to_paginated_response(
        items: List[DomainGenerationResponseModel],
        page: int,
        count_per_page: int,
        total_count: int
    ) -> ApplicationGenerationPaginationResponseDto:
        """Create a paginated response from a list of domain models"""
        # Convert domain models to DTOs
        generation_dtos = [
            GenerationMapper.to_application_generation_response_dto(model)
            for model in items
        ]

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
        return ApplicationGenerationPaginationResponseDto(
            meta=meta,
            items=generation_dtos
        )

    @staticmethod
    def domain_dict_to_generation_response_dto(
        domain_dict: Dict,
    ) -> ApplicationGenerationResponseDto:
        """Convert domain dictionary to generation response DTO"""
        # Ensure IDs are strings with consistent formatting
        id_str = str(domain_dict["id"]) if domain_dict.get("id") else None
        job_id_str = str(domain_dict.get("job_id")) if domain_dict.get("job_id") else None

        return ApplicationGenerationResponseDto(
            id=id_str,
            jobId=job_id_str,
            launched_at=domain_dict.get("launched_at"),
            batch_1_status=domain_dict.get("batch_1_status"),
            batch_1_updated_at=domain_dict.get("batch_1_updated_at"),
            batch_2_status=domain_dict.get("batch_2_status"),
            batch_2_updated_at=domain_dict.get("batch_2_updated_at"),
            batch_3_status=domain_dict.get("batch_3_status"),
            batch_3_updated_at=domain_dict.get("batch_3_updated_at"),
            batch_4_status=domain_dict.get("batch_4_status"),
            batch_4_updated_at=domain_dict.get("batch_4_updated_at"),
            batch_5_status=domain_dict.get("batch_5_status"),
            batch_5_updated_at=domain_dict.get("batch_5_updated_at"),
            createdAt=domain_dict["created_at"],
            updatedAt=domain_dict["updated_at"],
            deletedAt=domain_dict.get("deleted_at"),
        )

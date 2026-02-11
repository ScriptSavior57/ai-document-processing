from typing import Optional

from app.application.dtos.floor_dtos import (
    ApplicationFloorCreateRequestDto,
    ApplicationFloorExpandedResponseDto,
    ApplicationFloorFilterDto,
    ApplicationFloorResponseDto,
    ApplicationFloorUpdateRequestDto,
)
from app.application.dtos.job_dtos import ApplicationJobSimpleResponseDto
from app.domain.models.floor_models import (
    DomainFloorCreateModel,
    DomainFloorFilterModel,
    DomainFloorResponseModel,
    DomainFloorUpdateModel,
)


class FloorMapper:
    """Mapper for converting between Floor domain models and DTOs."""

    @staticmethod
    def to_domain_floor_create_model(
        dto: ApplicationFloorCreateRequestDto,
    ) -> DomainFloorCreateModel:
        """Convert application DTO to domain create model."""
        return DomainFloorCreateModel(
            name=dto.name,
            job_id=dto.jobId,
            uploaded_drawing_type=dto.uploadedDrawingType,
        )

    @staticmethod
    def to_domain_floor_update_model(
        floor_id: str, dto: ApplicationFloorUpdateRequestDto
    ) -> DomainFloorUpdateModel:
        """Convert application DTO to domain update model."""
        return DomainFloorUpdateModel(
            name=dto.name,
            job_id=dto.jobId,
            uploaded_drawing_type=dto.uploadedDrawingType,
        )

    @staticmethod
    def to_domain_floor_filter_model(
        dto: ApplicationFloorFilterDto,
    ) -> DomainFloorFilterModel:
        """Convert application filter DTO to domain filter model."""
        return DomainFloorFilterModel(
            search=dto.search,
            deleted=dto.deleted,
            job_id=dto.jobId,
            uploaded_drawing_type=dto.uploadedDrawingType,
            # expand parameter is ignored in domain logic
        )

    @staticmethod
    def to_application_floor_response_dto(
        model: DomainFloorResponseModel,
    ) -> ApplicationFloorResponseDto:
        """Convert domain response model to application response DTO."""
        return ApplicationFloorResponseDto(
            id=model.id,
            name=model.name,
            jobId=model.job_id,
            uploadedDrawingType=model.uploaded_drawing_type,
            createdAt=model.created_at,
            updatedAt=model.updated_at,
            deletedAt=model.deleted_at,
        )

    @staticmethod
    def to_floor_expanded_response_dto(
        model: DomainFloorResponseModel,
        job: Optional[ApplicationJobSimpleResponseDto] = None,
    ) -> ApplicationFloorExpandedResponseDto:
        """Map domain model to expanded application DTO with related entities."""
        floor_dto = ApplicationFloorExpandedResponseDto(
            id=model.id,
            name=model.name,
            uploadedDrawingType=model.uploaded_drawing_type,
            createdAt=model.created_at,
            updatedAt=model.updated_at,
            deletedAt=model.deleted_at,
            jobId=model.job_id,
            job=job,
        )
        return floor_dto

from app.application.dtos.job_dtos import ApplicationJobResponseDto
from app.application.dtos.room_dtos import (
    ApplicationRoomCreateRequestDto,
    ApplicationRoomExpandResponseDto,
    ApplicationRoomResponseDto,
    ApplicationRoomUpdateRequestDto,
)
from app.domain.models.room_models import (
    DomainRoomCreateModel,
    DomainRoomResponseModel,
    DomainRoomUpdateModel,
)


class RoomMapper:
    @staticmethod
    def to_domain_room_create_model(dto: ApplicationRoomCreateRequestDto) -> DomainRoomCreateModel:
        """Convert application create DTO to domain create model"""
        return DomainRoomCreateModel(
            name=dto.name,
            uploaded_drawing_type=dto.uploadedDrawingType,
            file_id=dto.fileId,
            job_id=dto.jobId,
            generation_id=dto.generationId,
        )

    @staticmethod
    def to_domain_room_update_model(dto: ApplicationRoomUpdateRequestDto, room_id: str) -> DomainRoomUpdateModel:
        """Convert application update DTO to domain update model"""
        return DomainRoomUpdateModel(
            id=room_id,
            name=dto.name,
            uploaded_drawing_type=dto.uploadedDrawingType,
            file_id=dto.fileId,
            job_id=dto.jobId,
            generation_id=dto.generationId,
        )

    @staticmethod
    def to_application_room_response_dto(
        domain: DomainRoomResponseModel,
    ) -> ApplicationRoomResponseDto:
        """Convert domain response model to basic application response DTO"""
        return ApplicationRoomResponseDto(
            id=domain.id,
            name=domain.name,
            uploadedDrawingType=domain.uploaded_drawing_type,
            fileId=domain.file_id,
            jobId=domain.job_id,
            generationId=domain.generation_id,
            createdAt=domain.created_at,
            updatedAt=domain.updated_at,
            deletedAt=domain.deleted_at,
        )

    @staticmethod
    def to_application_room_expand_response_dto_legacy(
        domain: DomainRoomResponseModel,
    ) -> ApplicationRoomExpandResponseDto:
        """Convert domain response model to application expanded response DTO (legacy method)"""
        return ApplicationRoomExpandResponseDto(
            id=domain.id,
            name=domain.name,
            uploadedDrawingType=domain.uploaded_drawing_type,
            fileId=domain.file_id,
            jobId=domain.job_id,
            generationId=domain.generation_id,
            createdAt=domain.created_at,
            updatedAt=domain.updated_at,
            deletedAt=domain.deleted_at,
        )

    @staticmethod
    def to_application_room_expand_response_dto(
        domain: DomainRoomResponseModel,
        job: ApplicationJobResponseDto
    ) -> ApplicationRoomExpandResponseDto:
        """Convert domain response model to application expanded response DTO"""
        return ApplicationRoomExpandResponseDto(
            id=domain.id,
            name=domain.name,
            uploadedDrawingType=domain.uploaded_drawing_type,
            fileId=domain.file_id,
            jobId=domain.job_id,
            generationId=domain.generation_id,
            createdAt=domain.created_at,
            updatedAt=domain.updated_at,
            deletedAt=domain.deleted_at,
            # Add expanded fields when needed
            job=job
        )

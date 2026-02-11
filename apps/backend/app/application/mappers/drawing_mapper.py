from typing import List

from app.application.dtos.drawing_dtos import (
    ApplicationDrawingCreateRequestDto,
    ApplicationDrawingResponseDto,
    ApplicationDrawingUpdateRequestDto,
    ApplicationDrawingWithContextResponseDto,
)
from app.domain.models.drawing_models import (
    DomainDrawingUpdateModel,
    DrawingDomain,
    DrawingModel,
    DrawingModelWithContext,
)
from app.shared.constants import DRAWING_TYPE_JA_TO_EN, DrawingTypeEn


class DrawingMapper:
    """Mapper for converting between domain and application drawing DTOs"""

    @staticmethod
    def _convert_japanese_type_to_english(japanese_type: str) -> str:
        """Convert Japanese drawing type to English"""
        if not japanese_type:
            return DrawingTypeEn.OTHER
        return DRAWING_TYPE_JA_TO_EN.get(japanese_type.strip(), DrawingTypeEn.OTHER)

    @staticmethod
    def to_domain_create(dto: ApplicationDrawingCreateRequestDto) -> DrawingDomain:
        """Map application create DTO to domain entity"""
        # Use extractedType from frontend for both fields
        extracted_type = dto.extractedType
        uploaded_drawing_type = None

        if extracted_type:
            # Use the Japanese type as extracted_type
            # Convert to English for uploaded_drawing_type
            uploaded_drawing_type = DrawingMapper._convert_japanese_type_to_english(extracted_type)

        return DrawingDomain(
            name=dto.name,
            file=dto.file,
            uploaded_file_id=dto.uploadedFileId,
            page=dto.page,
            extracted_type=extracted_type,
            uploaded_drawing_type=uploaded_drawing_type,
            job_id=dto.jobId,
        )

    @staticmethod
    def to_domain_update(dto: ApplicationDrawingUpdateRequestDto) -> DomainDrawingUpdateModel:
        """Map application update DTO to domain update model"""
        # Use extractedType from frontend for both fields
        extracted_type = dto.extractedType
        uploaded_drawing_type = None

        if extracted_type:
            # Use the Japanese type as extracted_type
            # Convert to English for uploaded_drawing_type
            uploaded_drawing_type = DrawingMapper._convert_japanese_type_to_english(extracted_type)

        return DomainDrawingUpdateModel(
            name=dto.name,
            file=dto.file,
            uploaded_file_id=dto.uploadedFileId,
            page=dto.page,
            extracted_type=extracted_type,
            uploaded_drawing_type=uploaded_drawing_type,
        )

    @staticmethod
    def to_response_dto(model: DrawingModel) -> ApplicationDrawingResponseDto:
        """Map domain model to application response DTO"""
        return ApplicationDrawingResponseDto(
            id=model.id,
            name=model.name,
            file=model.file,
            uploadedFileId=model.uploaded_file_id,
            page=model.page,
            extractedType=model.extracted_type,
            uploadedDrawingType=model.uploaded_drawing_type,
            createdAt=model.created_at,
            updatedAt=model.updated_at,
            deletedAt=model.deleted_at,
        )

    @staticmethod
    def to_response_dto_with_context(model: DrawingModelWithContext) -> ApplicationDrawingWithContextResponseDto:
        """Map domain model to application response DTO with context"""
        return ApplicationDrawingWithContextResponseDto(
            id=model.id,
            name=model.name,
            file=model.file,
            uploadedFileId=model.uploaded_file_id,
            page=model.page,
            extractedType=model.extracted_type,
            uploadedDrawingType=model.uploaded_drawing_type,
            createdAt=model.created_at,
            updatedAt=model.updated_at,
            deletedAt=model.deleted_at,
            previousDrawing=DrawingMapper.to_response_dto(model.previous_drawing) if model.previous_drawing else None,
            nextDrawing=DrawingMapper.to_response_dto(model.next_drawing) if model.next_drawing else None,
        )

    @staticmethod
    def to_response_dto_list(models: List[DrawingModel]) -> List[ApplicationDrawingResponseDto]:
        """Map domain model list to application response DTO list"""
        return [DrawingMapper.to_response_dto(model) for model in models]

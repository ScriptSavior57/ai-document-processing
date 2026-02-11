from typing import List

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.drawing_equipment_dtos import (
    DrawingEquipmentCreateRequestDto,
    DrawingEquipmentExpandResponseDto,
    DrawingEquipmentPaginationResponseDto,
    DrawingEquipmentResponseDto,
    DrawingEquipmentUpdateRequestDto,
)
from app.domain.models.drawing_equipment_relations_models import (
    DomainDrawingEquipmentRelationsCreateModel,
    DomainDrawingEquipmentRelationsExpandedModel,
    DomainDrawingEquipmentRelationsFilterModel,
    DomainDrawingEquipmentRelationsResponseModel,
    DomainDrawingEquipmentRelationsUpdateModel,
)


class DrawingEquipmentRelationsMapper:
    """Mapper class for drawing-element relations"""

    @staticmethod
    def to_domain_create_model(dto: DrawingEquipmentCreateRequestDto) -> DomainDrawingEquipmentRelationsCreateModel:
        """Convert DTO to domain create model"""
        return DomainDrawingEquipmentRelationsCreateModel(
            drawingId=dto.drawingId,
            equipmentId=dto.equipmentId,
            background_image_size=dto.backgroundImageSize,
            background_image_path=dto.backgroundImagePath,
            points_pt=dto.pointsPt,
        )

    @staticmethod
    def to_domain_update_model(id: str, dto: DrawingEquipmentUpdateRequestDto) -> DomainDrawingEquipmentRelationsUpdateModel:
        """Convert DTO to domain update model"""
        return DomainDrawingEquipmentRelationsUpdateModel(
            id=id,
            drawingId=dto.drawingId,
            equipmentId=dto.equipmentId,
            background_image_size=dto.backgroundImageSize,
            background_image_path=dto.backgroundImagePath,
            points_pt=dto.pointsPt,
        )

    @staticmethod
    def to_domain_filter_model(drawing_id: str = None, equipment_id: str = None, equipment_name: str = None) -> DomainDrawingEquipmentRelationsFilterModel:
        """Convert filter parameters to domain filter model"""
        return DomainDrawingEquipmentRelationsFilterModel(
            drawing_id=drawing_id,
            equipment_id=equipment_id,
            equipment_name=equipment_name,
        )

    @staticmethod
    def to_response_dto(domain_model: DomainDrawingEquipmentRelationsResponseModel) -> DrawingEquipmentResponseDto:
        """Convert domain model to response DTO"""
        background_image_size = domain_model.background_image_size
        if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
            background_image_size = {"width": 2000, "height": 1125}

        return DrawingEquipmentResponseDto(
            id=domain_model.id,
            drawingId=domain_model.drawingId,
            equipmentId=domain_model.equipmentId,
            backgroundImageSize=background_image_size,
            backgroundImagePath=domain_model.background_image_path,
            pointsPt=domain_model.points_pt,
        )

    @staticmethod
    def to_expanded_response_dto(domain_model: DomainDrawingEquipmentRelationsExpandedModel) -> DrawingEquipmentExpandResponseDto:
        """Convert expanded domain model to expanded response DTO"""
        background_image_size = domain_model.background_image_size
        if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
            background_image_size = {"width": 2000, "height": 1125}

        return DrawingEquipmentExpandResponseDto(
            id=domain_model.id,
            drawingId=domain_model.drawingId,
            equipmentId=domain_model.equipmentId,
            backgroundImageSize=background_image_size,
            backgroundImagePath=domain_model.background_image_path,
            pointsPt=domain_model.points_pt,
            drawing=domain_model.generation,
            element=domain_model.file,
        )

    @staticmethod
    def to_paginated_response_dto(
        domain_models: List[DomainDrawingEquipmentRelationsResponseModel],
        total_count: int,
        page: int,
        count_per_page: int
    ) -> DrawingEquipmentPaginationResponseDto:
        """Convert list of domain models to paginated response DTO"""
        return DrawingEquipmentPaginationResponseDto(
            data=[DrawingEquipmentRelationsMapper.to_response_dto(model) for model in domain_models],
            meta=ApplicationPaginationMetaDto(
                total=total_count,
                page=page,
                count_per_page=count_per_page,
                total_pages=(total_count + count_per_page - 1) // count_per_page,
            ),
        )

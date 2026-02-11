from datetime import datetime
from typing import List

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.drawing_table_figure_dtos import (
    DrawingTableFigureCreateRequestDto,
    DrawingTableFigureExpandResponseDto,
    DrawingTableFigurePaginationResponseDto,
    DrawingTableFigureResponseDto,
    DrawingTableFigureUpdateRequestDto,
)

# Removed unused mapper imports as expand functionality is no longer used
from app.domain.models.drawing_figure_relations_models import (
    DomainDrawingFigureRelationsCreateModel,
    DomainDrawingFigureRelationsFilterModel,
    DomainDrawingFigureRelationsResponseModel,
    DomainDrawingFigureRelationsUpdateModel,
)


class DrawingFigureRelationsMapper:
    """Mapper class for Drawing Figure Relations entities between application and domain layers"""

    @staticmethod
    def to_domain_create_model(dto: DrawingTableFigureCreateRequestDto) -> DomainDrawingFigureRelationsCreateModel:
        """Convert application create request DTO to domain create model"""
        return DomainDrawingFigureRelationsCreateModel(
            drawingId=dto.drawingId,
            tableFigureId=dto.tableFigureId,
            backgroundImageSize=dto.backgroundImageSize,
            backgroundImagePath=dto.backgroundImagePath,
            points_pt=dto.pointsPt,  # Direct assignment - points as list
        )

    @staticmethod
    def to_domain_update_model(id: str, dto: DrawingTableFigureUpdateRequestDto) -> DomainDrawingFigureRelationsUpdateModel:
        """Convert application update request DTO to domain update model"""
        return DomainDrawingFigureRelationsUpdateModel(
            id=id,
            drawingId=dto.drawingId,
            tableFigureId=dto.tableFigureId,
            backgroundImageSize=dto.backgroundImageSize,
            backgroundImagePath=dto.backgroundImagePath,
            points_pt=dto.pointsPt,  # Direct assignment - points as list
        )

    @staticmethod
    def to_domain_filter_model(drawing_id: str | None, table_figure_id: str | None, table_figure_name: str | None = None) -> DomainDrawingFigureRelationsFilterModel:
        """Convert filter parameters to domain filter model"""
        return DomainDrawingFigureRelationsFilterModel(
            drawingId=drawing_id,
            tableFigureId=table_figure_id,
            tableFigureName=table_figure_name,
        )

    @staticmethod
    def to_application_response_dto(domain_model: DomainDrawingFigureRelationsResponseModel) -> DrawingTableFigureResponseDto:
        """Convert domain response model to application response DTO"""
        return DrawingTableFigureResponseDto(
            id=domain_model.id,
            drawingId=domain_model.drawingId,
            tableFigureId=domain_model.tableFigureId,
            backgroundImageSize=domain_model.backgroundImageSize,
            backgroundImagePath=domain_model.backgroundImagePath,
            pointsPt=domain_model.points_pt,  # Direct assignment - points as list
            createdAt=datetime.now(),
            updatedAt=datetime.now(),
            deletedAt=None,
        )

    @staticmethod
    def to_application_expand_response_dto(domain_model: DomainDrawingFigureRelationsResponseModel) -> DrawingTableFigureExpandResponseDto:
        """Convert domain response model to application expand response DTO (for backward compatibility)"""
        return DrawingTableFigureExpandResponseDto(
            id=domain_model.id,
            drawingId=domain_model.drawingId,
            tableFigureId=domain_model.tableFigureId,
            drawing=None,  # No longer fetch related entities
            tableFigure=None,   # No longer fetch related entities
            backgroundImageSize=domain_model.backgroundImageSize,
            backgroundImagePath=domain_model.backgroundImagePath,
            pointsPt=domain_model.points_pt,  # Direct assignment - points as list
            createdAt=datetime.now(),  # Simulated timestamp for DTO compatibility
            updatedAt=datetime.now(),  # Simulated timestamp for DTO compatibility
            deletedAt=None,
        )

    @staticmethod
    def to_application_paginated_response_dto(
        domain_models: List[DomainDrawingFigureRelationsResponseModel],
        total_count: int,
        page: int,
        count_per_page: int
    ) -> DrawingTableFigurePaginationResponseDto:
        """Convert domain models to paginated response DTO with metadata"""
        items = [
            DrawingFigureRelationsMapper.to_application_response_dto(model)
            for model in domain_models
        ]

        total_pages = (total_count + count_per_page - 1) // count_per_page if count_per_page > 0 else 0

        meta = ApplicationPaginationMetaDto(
            page=page,
            countPerPage=count_per_page,
            totalPages=total_pages,
            totalCount=total_count
        )

        return DrawingTableFigurePaginationResponseDto(
                meta=meta,
                items=items
            )

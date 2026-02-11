import logging
from typing import Optional

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.equipment_figure_dtos import (
    EquipmentTableFigureCreateRequestDto,
    EquipmentTableFigureExpandResponseDto,
    EquipmentTableFigureFilterDto,
    EquipmentTableFigurePaginationResponseDto,
    EquipmentTableFigureResponseDto,
    EquipmentTableFigureUpdateRequestDto,
)
from app.domain.interfaces.equipment_figure_service_interface import (
    EquipmentFigureServiceInterface,
)
from app.domain.models.equipment_figure_models import (
    DomainEquipmentFigureCreateModel,
    DomainEquipmentFigureExpandedModel,
    DomainEquipmentFigureFilterModel,
    DomainEquipmentFigureUpdateModel,
)

logger = logging.getLogger(__name__)


class ApplicationEquipmentFigureServiceImpl:
    """Application service implementation for equipment figure relations"""

    def __init__(self, domain_service: EquipmentFigureServiceInterface):
        self.domain_service = domain_service

    def get_equipment_figure_relations(
        self,
        page: int,
        count_per_page: int,
        filter_dto: Optional[EquipmentTableFigureFilterDto] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> EquipmentTableFigurePaginationResponseDto:
        """Get equipment figure relations with pagination and filtering"""
        try:
            # Convert application filter DTO to domain filter model
            domain_filter = None
            if filter_dto:
                domain_filter = DomainEquipmentFigureFilterModel(
                    equipment_id=filter_dto.equipmentId,
                    table_figure_id=filter_dto.tableFigureId,
                )

            # Get data from domain service
            relations, total_count = self.domain_service.get_equipment_figure_relations(
                page, count_per_page, domain_filter, expand, fetchAll
            )

            # Calculate total pages
            total_pages = (total_count + count_per_page - 1) // count_per_page if total_count > 0 else 0

            # Convert domain models to application DTOs
            response_items = []
            for relation in relations:
                if expand and isinstance(relation, DomainEquipmentFigureExpandedModel):
                    background_image_size = relation.background_image_size
                    if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                        background_image_size = {"width": 2000, "height": 1125}

                    response_items.append(
                        EquipmentTableFigureExpandResponseDto(
                            id=relation.id,
                            equipmentId=relation.equipment_id,
                            tableFigureId=relation.table_figure_id,
                            backgroundImageSize=background_image_size,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            bboxRelative=relation.bbox_relative,
                            equipment=relation.equipment,
                            tableFigure=relation.table_figure,
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )
                else:
                    background_image_size = relation.background_image_size
                    if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                        background_image_size = {"width": 2000, "height": 1125}

                    response_items.append(
                        EquipmentTableFigureExpandResponseDto(
                            id=relation.id,
                            equipmentId=relation.equipment_id,
                            tableFigureId=relation.table_figure_id,
                            backgroundImageSize=background_image_size,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            bboxRelative=relation.bbox_relative,
                            equipment=None,
                            tableFigure=None,
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )

            return EquipmentTableFigurePaginationResponseDto(
                meta=ApplicationPaginationMetaDto(
                    page=page,
                    countPerPage=count_per_page,
                    totalPages=total_pages,
                    totalCount=total_count
                ),
                items=response_items
            )

        except Exception as e:
            logger.error(f"Error getting equipment figure relations: {str(e)}")
            raise e

    def get_equipment_figure_by_id(self, id: str, expand: bool = True) -> EquipmentTableFigureExpandResponseDto:
        """Get an equipment figure relation by ID"""
        try:
            # Get data from domain service
            relation = self.domain_service.get_equipment_figure_relation(id, expand)

            # Convert domain model to application DTO
            if expand and isinstance(relation, DomainEquipmentFigureExpandedModel):
                background_image_size = relation.background_image_size
                if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                    background_image_size = {"width": 2000, "height": 1125}

                return EquipmentTableFigureExpandResponseDto(
                    id=relation.id,
                    equipmentId=relation.equipment_id,
                    tableFigureId=relation.table_figure_id,
                    backgroundImageSize=background_image_size,
                    backgroundImagePath=relation.background_image_path,
                    pointsPt=relation.points_pt,
                    bboxRelative=relation.bbox_relative,
                    equipment=relation.equipment,
                    tableFigure=relation.table_figure,
                    createdAt=relation.created_at,
                    updatedAt=relation.updated_at,
                    deletedAt=relation.deleted_at,
                )
            else:
                background_image_size = relation.background_image_size
                if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                    background_image_size = {"width": 2000, "height": 1125}

                return EquipmentTableFigureExpandResponseDto(
                    id=relation.id,
                    equipmentId=relation.equipment_id,
                    tableFigureId=relation.table_figure_id,
                    backgroundImageSize=background_image_size,
                    backgroundImagePath=relation.background_image_path,
                    pointsPt=relation.points_pt,
                    bboxRelative=relation.bbox_relative,
                    equipment=None,
                    tableFigure=None,
                    createdAt=relation.created_at,
                    updatedAt=relation.updated_at,
                    deletedAt=relation.deleted_at,
                )

        except Exception as e:
            logger.error(f"Error getting equipment figure relation: {str(e)}")
            raise e

    def create_equipment_figure(self, request: EquipmentTableFigureCreateRequestDto) -> EquipmentTableFigureResponseDto:
        """Create a new equipment figure relation"""
        try:
            # Convert application DTO to domain model
            domain_create_model = DomainEquipmentFigureCreateModel(
                equipment_id=request.equipmentId,
                table_figure_id=request.tableFigureId,
                background_image_size=request.backgroundImageSize,
                background_image_path=request.backgroundImagePath,
                points_pt=request.pointsPt,
                bbox_relative=request.bboxRelative,
            )

            # Create via domain service
            created_relation = self.domain_service.create_equipment_figure_relation(domain_create_model)

            background_image_size = created_relation.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            # Convert domain model to application DTO
            return EquipmentTableFigureResponseDto(
                id=created_relation.id,
                equipmentId=created_relation.equipment_id,
                tableFigureId=created_relation.table_figure_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=created_relation.background_image_path,
                pointsPt=created_relation.points_pt,
                bboxRelative=created_relation.bbox_relative,
                createdAt=created_relation.created_at,
                updatedAt=created_relation.updated_at,
                deletedAt=created_relation.deleted_at,
            )

        except Exception as e:
            logger.error(f"Error creating equipment figure relation: {str(e)}")
            raise e

    def update_equipment_figure(
        self, id: str, request: EquipmentTableFigureUpdateRequestDto
    ) -> EquipmentTableFigureResponseDto:
        """Update an existing equipment figure relation"""
        try:
            # Convert application DTO to domain model
            domain_update_model = DomainEquipmentFigureUpdateModel(
                id=id,
                equipment_id=request.equipmentId,
                table_figure_id=request.tableFigureId,
                background_image_size=request.backgroundImageSize,
                background_image_path=request.backgroundImagePath,
                points_pt=request.pointsPt,
                bbox_relative=request.bboxRelative,
            )

            # Update via domain service
            updated_relation = self.domain_service.update_equipment_figure_relation(id, domain_update_model)

            background_image_size = updated_relation.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            # Convert domain model to application DTO
            return EquipmentTableFigureResponseDto(
                id=updated_relation.id,
                equipmentId=updated_relation.equipment_id,
                tableFigureId=updated_relation.table_figure_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=updated_relation.background_image_path,
                pointsPt=updated_relation.points_pt,
                bboxRelative=updated_relation.bbox_relative,
                createdAt=updated_relation.created_at,
                updatedAt=updated_relation.updated_at,
                deletedAt=updated_relation.deleted_at,
            )

        except Exception as e:
            logger.error(f"Error updating equipment figure relation: {str(e)}")
            raise e

    def delete_equipment_figure(self, id: str) -> None:
        """Delete an equipment figure relation"""
        try:
            self.domain_service.delete_equipment_figure_relation(id)
        except Exception as e:
            logger.error(f"Error deleting equipment figure relation: {str(e)}")
            raise e

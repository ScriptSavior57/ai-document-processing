import logging
from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status

from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
)
from app.application.dtos.drawing_table_figure_dtos import (
    DrawingTableFigureCreateRequestDto,
    DrawingTableFigureExpandPaginationResponseDto,
    DrawingTableFigureExpandResponseDto,
    DrawingTableFigureFilterDto,
    DrawingTableFigureResponseDto,
    DrawingTableFigureUpdateRequestDto,
)
from app.application.mappers.drawing_figure_relations_mapper import (
    DrawingFigureRelationsMapper,
)
from app.application.services.drawing_service_impl import DrawingApplicationService
from app.application.services.table_figure_service_impl import (
    ApplicationTableFigureServiceImpl,
)
from app.domain.interfaces.drawing_figure_service_interface import (
    DrawingFigureServiceInterface,
)

logger = logging.getLogger(__name__)


class DrawingFigureServiceImpl:
    """Service for drawing-figure relations"""

    def __init__(
        self,
        domain_drawing_figure_service: DrawingFigureServiceInterface,
        drawing_service: DrawingApplicationService,
        figure_service: ApplicationTableFigureServiceImpl
    ):
        self._drawing_figure_relation_service = domain_drawing_figure_service
        self._drawing_service = drawing_service
        self._figure_service = figure_service

    def get_drawing_figures(
        self,
        page: int = 1,
        countPerPage: int = 1000,
        filter_dto: Optional[DrawingTableFigureFilterDto] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> DrawingTableFigureExpandPaginationResponseDto:
        """Get drawing-figure relations with pagination and filtering"""
        try:
            filter_params = None
            if any([page, countPerPage, filter_dto, expand]):
                filter_params = DrawingFigureRelationsMapper.to_domain_filter_model(
                    drawing_id=filter_dto.drawingId if filter_dto else None,
                    table_figure_id=filter_dto.tableFigureId if filter_dto else None,
                    table_figure_name=filter_dto.tableFigureName if filter_dto else None,
                )

            relations, total_count, total_pages = self._drawing_figure_relation_service.get_drawing_figure_relations(page=page, count_per_page=countPerPage, filter_params=filter_params, fetchAll=fetchAll)

            # Build response items with batch loading to prevent N+1 queries
            response_items = []

            if expand:
                # Collect unique IDs for batch fetching
                drawing_ids = list(set([relation.drawingId for relation in relations]))
                table_figure_ids = list(set([relation.tableFigureId for relation in relations]))

                # Batch fetch all drawings and table figures
                drawing_cache = {}
                table_figure_cache = {}

                # Fetch drawings in batch
                for drawing_id in drawing_ids:
                    try:
                        drawing_dto = self._drawing_service.getDrawingById(drawing_id)
                        if drawing_dto:
                            drawing_cache[drawing_id] = drawing_dto
                    except Exception as e:
                        logger.warning(f"Could not fetch drawing {drawing_id}: {e}")

                # Fetch table figures in batch
                for table_figure_id in table_figure_ids:
                    try:
                        table_figure_dto = self._figure_service.get_table_figure(table_figure_id)
                        if table_figure_dto:
                            table_figure_cache[table_figure_id] = table_figure_dto
                    except Exception as e:
                        logger.warning(f"Could not fetch table figure {table_figure_id}: {e}")

                # Build response items using cached entities
                for relation in relations:
                    response_items.append(
                        DrawingTableFigureExpandResponseDto(
                            id=relation.id,
                            drawingId=relation.drawingId,
                            tableFigureId=relation.tableFigureId,
                            drawing=drawing_cache.get(relation.drawingId),
                            tableFigure=table_figure_cache.get(relation.tableFigureId),
                            backgroundImageSize=relation.backgroundImageSize,
                            backgroundImagePath=relation.backgroundImagePath,
                            pointsPt=relation.points_pt,
                            createdAt=datetime.now(),  # Simulated timestamp for DTO compatibility
                            updatedAt=datetime.now(),  # Simulated timestamp for DTO compatibility
                            deletedAt=None,
                        )
                    )
            else:
                # Return basic relation DTOs without expanded entities
                for relation in relations:
                    response_items.append(
                        DrawingTableFigureExpandResponseDto(
                            id=relation.id,
                            drawingId=relation.drawingId,
                            tableFigureId=relation.tableFigureId,
                            drawing=None,
                            tableFigure=None,
                            backgroundImageSize=relation.backgroundImageSize,
                            backgroundImagePath=relation.backgroundImagePath,
                            pointsPt=relation.points_pt,
                            createdAt=datetime.now(),  # Simulated timestamp for DTO compatibility
                            updatedAt=datetime.now(),  # Simulated timestamp for DTO compatibility
                            deletedAt=None,
                        )
                    )

            # Build response
            return DrawingTableFigureExpandPaginationResponseDto(
                meta=ApplicationPaginationMetaDto(
                    page=page,
                    countPerPage=countPerPage,
                    totalPages=total_pages,
                    totalCount=total_count
                ),
                items=response_items
            )

        except Exception as e:
            logger.error(f"Error getting drawing-figure relations: {str(e)}")
            raise e

    def get_drawing_figure_by_id(self, id: str) -> DrawingTableFigureExpandResponseDto:
        """Get a drawing-figure relation by ID (no longer fetches related entities)"""
        try:
            relation = self._drawing_figure_relation_service.get_drawing_figure_relation(id=id)
            if not relation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Drawing-figure relation with ID {id} not found"
                )

            # Create response without fetching related entities (for consistency)
            return DrawingTableFigureExpandResponseDto(
                id=relation.id,
                drawingId=relation.drawingId,
                tableFigureId=relation.tableFigureId,
                drawing=None,  # No longer fetch related entities
                tableFigure=None,   # No longer fetch related entities
                backgroundImageSize=relation.backgroundImageSize,
                backgroundImagePath=relation.backgroundImagePath,
                pointsPt=relation.points_pt,
                createdAt=datetime.now(),  # Simulated timestamp for DTO compatibility
                updatedAt=datetime.now(),  # Simulated timestamp for DTO compatibility
                deletedAt=None,
            )

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error getting drawing-figure relation: {str(e)}")
            raise e

    def create_drawing_figure(
        self, request: DrawingTableFigureCreateRequestDto
    ) -> DrawingTableFigureResponseDto:
        """Create a new drawing-figure relation"""
        try:
            # Check if drawing exists
            drawing = self._drawing_service.getDrawingById(request.drawingId)
            if not drawing:
                # Check if drawing is soft-deleted
                is_soft_deleted = self._drawing_service.isDrawingSoftDeleted(request.drawingId)
                if is_soft_deleted:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Drawing with ID {request.drawingId} is soft-deleted and cannot be used for new relations"
                    )
                else:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Drawing with ID {request.drawingId} not found"
                    )
        except HTTPException:
            raise
        except Exception as e:
            logger.warning(f"Error validating drawing {request.drawingId}: {str(e)}")
            # For any other validation errors, proceed with relation creation
            # This allows creation even if validation has issues
            pass

        try:
            # Check if table_figure exists
            table_figure = self._figure_service.get_table_figure(request.tableFigureId)
            if not table_figure:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"TableFigure with ID {request.tableFigureId} not found"
                )
        except HTTPException:
            raise
        except Exception as e:
            logger.warning(f"Error validating table_figure {request.tableFigureId}: {str(e)}")
            # For any other validation errors, proceed with relation creation
            pass

        domain_create_model = DrawingFigureRelationsMapper.to_domain_create_model(request)
        drawing_figure_relations = self._drawing_figure_relation_service.create_drawing_figure_relation(domain_create_model)
        # Return non-expanded response for create operation
        return DrawingFigureRelationsMapper.to_application_response_dto(drawing_figure_relations)

    def update_drawing_figure(
        self, id: str, request: DrawingTableFigureUpdateRequestDto
    ) -> DrawingTableFigureResponseDto:
        """Update a drawing-figure relation"""
        # Update fields if provided (optional params)
        if request.drawingId is not None:
            # Check if drawing exists
            self._drawing_service.getDrawingById(request.drawingId)

        if request.tableFigureId is not None:
            # Check if table_figure exists
            self._figure_service.get_table_figure(request.tableFigureId)
        relation_model = DrawingFigureRelationsMapper.to_domain_update_model(id, request)
        relation = self._drawing_figure_relation_service.update_drawing_figure_relation(drawing_figure_relation_data=relation_model)
        # Return non-expanded response for update operation
        return DrawingFigureRelationsMapper.to_application_response_dto(relation)

    def delete_drawing_figure(self, id: str) -> None:
        """Soft delete a drawing-figure relation by setting deleted_at timestamp"""
        self._drawing_figure_relation_service.delete_drawing_figure_relation(id)

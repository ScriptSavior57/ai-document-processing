import logging
from typing import Optional

from fastapi import HTTPException, status

from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.drawing_floor_dtos import (
    DrawingFloorCreateRequestDto,
    DrawingFloorExpandResponseDto,
    DrawingFloorFilterDto,
    DrawingFloorResponseDto,
    DrawingFloorUpdateRequestDto,
)
from app.application.services.drawing_service_impl import DrawingApplicationService
from app.application.services.floor_service_impl import ApplicationFloorService
from app.domain.interfaces.drawing_floor_service_interface import (
    DrawingFloorServiceInterface,
)
from app.domain.models.drawing_floor_models import (
    DomainDrawingFloorCreateModel,
    DomainDrawingFloorFilterModel,
    DomainDrawingFloorUpdateModel,
)

logger = logging.getLogger(__name__)


class DrawingFloorService:
    """Application service for drawing-floor relations"""

    def __init__(
        self,
        domain_drawing_floor_service: DrawingFloorServiceInterface,
        drawing_service: DrawingApplicationService,
        floor_service: ApplicationFloorService
    ):
        self.domain_service = domain_drawing_floor_service
        self.drawing_service = drawing_service
        self.floor_service = floor_service

    def get_drawing_floors(
        self,
        page: int = 1,
        countPerPage: int = 1000,
        filter_dto: Optional[DrawingFloorFilterDto] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> ApplicationPaginationResponseDto[DrawingFloorExpandResponseDto]:
        """Get drawing-floor relations with pagination and filtering"""
        try:
            # Convert application DTOs to domain models
            domain_filter = None
            if filter_dto:
                domain_filter = DomainDrawingFloorFilterModel(
                    drawing_id=filter_dto.drawingId,
                    floor_id=filter_dto.floorId,
                )

            # Call domain service
            relations, total_count, total_pages = self.domain_service.get_drawing_floor_relations(
                page=page,
                count_per_page=countPerPage,
                filter_params=domain_filter,
                expand=expand,
                fetchAll=fetchAll,
            )

            # Build response items with batch loading to prevent N+1 queries
            response_items = []

            if expand:
                # Collect unique IDs for batch fetching
                drawing_ids = list(set([relation.drawing_id for relation in relations]))
                floor_ids = list(set([relation.floor_id for relation in relations]))

                # Batch fetch all drawings and floors
                drawing_cache = {}
                floor_cache = {}

                # Fetch drawings in batch
                for drawing_id in drawing_ids:
                    try:
                        drawing_dto = self.drawing_service.getDrawingById(drawing_id)
                        if drawing_dto:
                            drawing_cache[drawing_id] = drawing_dto
                    except Exception as e:
                        logger.warning(f"Could not fetch drawing {drawing_id}: {e}")

                # Fetch floors in batch
                for floor_id in floor_ids:
                    try:
                        floor_dto = self.floor_service.get_floor(floor_id)
                        if floor_dto:
                            floor_cache[floor_id] = floor_dto
                    except Exception as e:
                        logger.warning(f"Could not fetch floor {floor_id}: {e}")

                # Build response items using cached entities
                for relation in relations:
                    background_image_size = relation.background_image_size
                    if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                        background_image_size = {"width": 2000, "height": 1125}

                    response_items.append(
                        DrawingFloorExpandResponseDto(
                            id=relation.id,
                            drawingId=relation.drawing_id,
                            floorId=relation.floor_id,
                            backgroundImageSize=background_image_size,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            bboxRelative=relation.bbox_relative,
                            drawing=drawing_cache.get(relation.drawing_id),
                            floor=floor_cache.get(relation.floor_id),
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )
            else:
                # Return basic relation DTOs without expanded entities
                for relation in relations:
                    background_image_size = relation.background_image_size
                    if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                        background_image_size = {"width": 2000, "height": 1125}

                    response_items.append(
                        DrawingFloorExpandResponseDto(
                            id=relation.id,
                            drawingId=relation.drawing_id,
                            floorId=relation.floor_id,
                            backgroundImageSize=background_image_size,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            bboxRelative=relation.bbox_relative,
                            drawing=None,
                            floor=None,
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )

            # Build response
            return ApplicationPaginationResponseDto[DrawingFloorExpandResponseDto](
                meta=ApplicationPaginationMetaDto(
                    page=page,
                    countPerPage=countPerPage,
                    totalPages=total_pages,
                    totalCount=total_count
                ),
                items=response_items
            )

        except ValueError as e:
            logger.error(f"Domain error getting drawing-floor relations: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error getting drawing-floor relations: {str(e)}")
            raise e

    def get_drawing_floor_by_id(self, id: str) -> DrawingFloorExpandResponseDto:
        """Get a drawing-floor relation by ID (no longer fetches related entities)"""
        try:
            # Call domain service
            relation = self.domain_service.get_drawing_floor_relation(id)

            background_image_size = relation.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            # Create response without fetching related entities (for consistency)
            return DrawingFloorExpandResponseDto(
                id=relation.id,
                drawingId=relation.drawing_id,
                floorId=relation.floor_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=relation.background_image_path,
                pointsPt=relation.points_pt,
                bboxRelative=relation.bbox_relative,
                drawing=None,  # No longer fetch related entities
                floor=None,    # No longer fetch related entities
                createdAt=relation.created_at,
                updatedAt=relation.updated_at,
                deletedAt=relation.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Domain error getting drawing-floor relation: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error getting drawing-floor relation: {str(e)}")
            raise e

    def create_drawing_floor(
        self, request: DrawingFloorCreateRequestDto
    ) -> DrawingFloorResponseDto:
        """Create a new drawing-floor relation"""
        try:
            # Validate that drawing and floor exist
            self.drawing_service.getDrawingById(request.drawingId)
            self.floor_service.get_floor(request.floorId)

            # Convert application DTO to domain model
            domain_create_model = DomainDrawingFloorCreateModel(
                drawing_id=request.drawingId,
                floor_id=request.floorId,
                background_image_size=request.backgroundImageSize,
                background_image_path=request.backgroundImagePath,
                points_pt=request.pointsPt,
                bbox_relative=request.bboxRelative
            )

            # Call domain service
            created_relation = self.domain_service.create_drawing_floor_relation(domain_create_model)

            background_image_size = created_relation.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            # Convert back to application DTO
            return DrawingFloorResponseDto(
                id=created_relation.id,
                drawingId=created_relation.drawing_id,
                floorId=created_relation.floor_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=created_relation.background_image_path,
                pointsPt=created_relation.points_pt,
                bboxRelative=created_relation.bbox_relative,
                createdAt=created_relation.created_at,
                updatedAt=created_relation.updated_at,
                deletedAt=created_relation.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Domain error creating drawing-floor relation: {str(e)}")
            # Check if it's a conflict error
            if "already exists" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=str(e)
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=str(e)
                )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creating drawing-floor relation: {str(e)}")
            raise e

    def update_drawing_floor(
        self, id: str, request: DrawingFloorUpdateRequestDto
    ) -> DrawingFloorResponseDto:
        """Update an existing drawing-floor relation"""
        try:
            # Validate that drawing and floor exist if being updated
            if request.drawingId is not None:
                self.drawing_service.getDrawingById(request.drawingId)
            if request.floorId is not None:
                self.floor_service.get_floor(request.floorId)

            # Convert application DTO to domain model
            domain_update_model = DomainDrawingFloorUpdateModel(
                id=id,
                drawing_id=request.drawingId,
                floor_id=request.floorId,
                background_image_size=request.backgroundImageSize,
                background_image_path=request.backgroundImagePath,
                points_pt=request.pointsPt,
                bbox_relative=request.bboxRelative
            )

            # Update via domain service
            updated_relation = self.domain_service.update_drawing_floor_relation(domain_update_model)

            background_image_size = updated_relation.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            # Convert back to application DTO
            return DrawingFloorResponseDto(
                id=updated_relation.id,
                drawingId=updated_relation.drawing_id,
                floorId=updated_relation.floor_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=updated_relation.background_image_path,
                pointsPt=updated_relation.points_pt,
                bboxRelative=updated_relation.bbox_relative,
                createdAt=updated_relation.created_at,
                updatedAt=updated_relation.updated_at,
                deletedAt=updated_relation.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Domain error updating drawing-floor relation: {str(e)}")
            # Check if it's a not found or conflict error
            if "not found" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=str(e)
                )
            elif "already exists" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=str(e)
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=str(e)
                )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error updating drawing-floor relation: {str(e)}")
            raise e

    def delete_drawing_floor(self, id: str) -> None:
        """Delete a drawing-floor relation"""
        try:
            # Call domain service
            self.domain_service.delete_drawing_floor_relation(id)

        except ValueError as e:
            logger.error(f"Domain error deleting drawing-floor relation: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error deleting drawing-floor relation: {str(e)}")
            raise e

import logging
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.drawing_room_dtos import (
    DrawingRoomCreateRequestDto,
    DrawingRoomExpandResponseDto,
    DrawingRoomFilterDto,
    DrawingRoomResponseDto,
    DrawingRoomUpdateRequestDto,
)
from app.application.dtos.room_dtos import ApplicationRoomResponseDto
from app.application.mappers.drawing_room_relations_mapper import (
    DrawingRoomRelationsMapper,
)
from app.application.services.drawing_service_impl import DrawingApplicationService
from app.application.services.room_service_impl import ApplicationRoomServiceImpl
from app.domain.models.drawing_room_models import DomainDrawingRoomFilterModel
from app.domain.services.drawing_room_service_impl import DomainDrawingRoomServiceImpl
from app.domain.services.room_service_impl import DomainRoomServiceImpl
from app.infrastructure.repositories.drawing_room_repository_impl import (
    DrawingRoomRepositoryImpl,
)
from app.infrastructure.repositories.room_repository_impl import RoomRepositoryImpl

logger = logging.getLogger(__name__)


class DrawingRoomService:
    """Application service for drawing-room relations"""

    def __init__(self, db: Session):
        self.db = db
        self.drawing_service = DrawingApplicationService(db)
        room_repository = RoomRepositoryImpl(db)
        self.room_service = ApplicationRoomServiceImpl(room_service=DomainRoomServiceImpl(room_repository), db_session=db)

        # Initialize domain service for drawing-room relations
        drawing_room_repository = DrawingRoomRepositoryImpl(db)
        self.domain_service = DomainDrawingRoomServiceImpl(drawing_room_repository)


    def get_drawing_rooms(
        self,
        page: int = 1,
        countPerPage: int = 1000,
        filter_dto: Optional[DrawingRoomFilterDto] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> ApplicationPaginationResponseDto[DrawingRoomExpandResponseDto]:
        """Get drawing-room relations with pagination and filtering"""
        try:
            # Convert application DTOs to domain models
            domain_filter = None
            if filter_dto:
                domain_filter = DomainDrawingRoomFilterModel(
                    drawing_id=filter_dto.drawingId,
                    room_id=filter_dto.roomId,
                    room_name=filter_dto.roomName,
                )

            # Call domain service
            relations, total_count, total_pages = self.domain_service.get_drawing_room_relations(
                page=page,
                count_per_page=countPerPage,
                filter_params=domain_filter,
                expand=expand,
                fetchAll=fetchAll
            )

            # Build response items with batch loading to prevent N+1 queries
            response_items = []

            if expand:
                # Collect unique IDs for batch fetching
                drawing_ids = list(set([relation.drawing_id for relation in relations]))
                room_ids = list(set([relation.room_id for relation in relations]))

                # Batch fetch all drawings and rooms
                drawing_cache = {}
                room_cache = {}

                # Fetch drawings in batch
                for drawing_id in drawing_ids:
                    try:
                        drawing_dto = self.drawing_service.getDrawingById(drawing_id)
                        if drawing_dto:
                            drawing_cache[drawing_id] = drawing_dto
                    except Exception as e:
                        logger.warning(f"Could not fetch drawing {drawing_id}: {e}")

                # Fetch rooms in batch
                for room_id in room_ids:
                    try:
                        room_dto = self.room_service.get_room(room_id)
                        if room_dto:
                            room_cache[room_id] = room_dto
                    except Exception as e:
                        logger.warning(f"Could not fetch room {room_id}: {e}")

                # Build response items using cached entities
                for relation in relations:
                    drawing = drawing_cache.get(relation.drawing_id)
                    room = room_cache.get(relation.room_id)

                    # Convert domain models to DTOs using mapper
                    background_image_size_dto = None
                    if relation.background_image_size:
                        background_image_size_dto = DrawingRoomRelationsMapper._domain_to_dto_bg_size(relation.background_image_size)
                    else:
                        # Create default background image size DTO
                        from app.application.dtos.drawing_room_dtos import (
                            BackgroundImageSizeDto,
                        )
                        background_image_size_dto = BackgroundImageSizeDto(width=2000, height=1125)

                    # points_pt is already a list, no conversion needed

                    bbox_relative_dto = None
                    if relation.bbox_relative is not None:
                        bbox_relative_dto = DrawingRoomRelationsMapper._domain_to_dto_bbox(relation.bbox_relative)

                    # Convert room to ApplicationRoomResponseDto if it exists
                    room_dto = None
                    if room:
                        # Convert ApplicationRoomExpandResponseDto to ApplicationRoomResponseDto
                        room_dto = ApplicationRoomResponseDto(
                            id=room.id,
                            name=room.name,
                            uploadedDrawingType=room.uploadedDrawingType,
                            jobId=room.jobId,
                            createdAt=room.createdAt,
                            updatedAt=room.updatedAt,
                            deletedAt=room.deletedAt,
                        )

                    response_items.append(
                        DrawingRoomExpandResponseDto(
                            id=relation.id,
                            drawingId=relation.drawing_id,
                            roomId=relation.room_id,
                            backgroundImageSize=background_image_size_dto,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            bboxRelative=bbox_relative_dto,
                            drawing=drawing,
                            room=room_dto,
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )
            else:
                # Non-expanded response - no need for related entity fetching
                for relation in relations:
                    # Convert domain models to DTOs using mapper
                    background_image_size_dto = None
                    if relation.background_image_size:
                        background_image_size_dto = DrawingRoomRelationsMapper._domain_to_dto_bg_size(relation.background_image_size)
                    else:
                        # Create default background image size DTO
                        from app.application.dtos.drawing_room_dtos import (
                            BackgroundImageSizeDto,
                        )
                        background_image_size_dto = BackgroundImageSizeDto(width=2000, height=1125)

                    # points_pt is already a list, no conversion needed

                    bbox_relative_dto = None
                    if relation.bbox_relative is not None:
                        bbox_relative_dto = DrawingRoomRelationsMapper._domain_to_dto_bbox(relation.bbox_relative)

                    response_items.append(
                        DrawingRoomExpandResponseDto(
                            id=relation.id,
                            drawingId=relation.drawing_id,
                            roomId=relation.room_id,
                            backgroundImageSize=background_image_size_dto,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            bboxRelative=bbox_relative_dto,
                            drawing=None,
                            room=None,
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )

            # Build response
            return ApplicationPaginationResponseDto[DrawingRoomExpandResponseDto](
                meta=ApplicationPaginationMetaDto(
                    page=page,
                    countPerPage=countPerPage,
                    totalPages=total_pages,
                    totalCount=total_count
                ),
                items=response_items
            )

        except ValueError as e:
            logger.error(f"Domain error getting drawing-room relations: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error getting drawing-room relations: {str(e)}")
            raise e

    def get_drawing_room_by_id(self, id: str) -> DrawingRoomExpandResponseDto:
        """Get a drawing-room relation by ID (always returns expanded for single item)"""
        try:
            # Call domain service
            relation = self.domain_service.get_drawing_room_relation(id)

            # Get drawing and room
            drawing = self.drawing_service.getDrawingById(relation.drawing_id)
            room = self.room_service.get_room(relation.room_id)

            # Convert domain models to DTOs using mapper
            background_image_size_dto = None
            if relation.background_image_size:
                background_image_size_dto = DrawingRoomRelationsMapper._domain_to_dto_bg_size(relation.background_image_size)
            else:
                # Create default background image size DTO
                from app.application.dtos.drawing_room_dtos import (
                    BackgroundImageSizeDto,
                )
                background_image_size_dto = BackgroundImageSizeDto(width=2000, height=1125)

            # points_pt is already a list, no conversion needed

            bbox_relative_dto = None
            if relation.bbox_relative:
                bbox_relative_dto = DrawingRoomRelationsMapper._domain_to_dto_bbox(relation.bbox_relative)

            # Convert room to ApplicationRoomResponseDto if it exists
            room_dto = None
            if room:
                room_dto = ApplicationRoomResponseDto(
                    id=room.id,
                    name=room.name,
                    uploadedDrawingType=room.uploadedDrawingType,
                    jobId=room.jobId,
                    createdAt=room.createdAt,
                    updatedAt=room.updatedAt,
                    deletedAt=room.deletedAt,
                )

            # Create response
            return DrawingRoomExpandResponseDto(
                id=relation.id,
                drawingId=relation.drawing_id,
                roomId=relation.room_id,
                backgroundImageSize=background_image_size_dto,
                backgroundImagePath=relation.background_image_path,
                pointsPt=relation.points_pt,
                bboxRelative=bbox_relative_dto,
                drawing=drawing,
                room=room_dto,
                createdAt=relation.created_at,
                updatedAt=relation.updated_at,
                deletedAt=relation.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Domain error getting drawing-room relation: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error getting drawing-room relation: {str(e)}")
            raise e

    def create_drawing_room(self, request: DrawingRoomCreateRequestDto) -> DrawingRoomResponseDto:
        """Create a new drawing-room relation"""
        # Check if drawing exists
        drawing = self.drawing_service.getDrawingById(request.drawingId)
        if not drawing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Drawing with ID {request.drawingId} not found"
            )

        # Check if room exists
        room = self.room_service.get_room(request.roomId)
        if not room:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Room with ID {request.roomId} not found"
            )

        domain_create_model = DrawingRoomRelationsMapper.to_domain_create_model(request)
        drawing_room_relation = self.domain_service.create_drawing_room_relation(domain_create_model)
        # Return non-expanded response for create operation
        return DrawingRoomRelationsMapper.to_application_response_dto(drawing_room_relation)

    def update_drawing_room(self, id: str, request: DrawingRoomUpdateRequestDto) -> DrawingRoomResponseDto:
        """Update a drawing-room relation"""
        # Update fields if provided (optional params)
        if request.drawingId is not None:
            # Check if drawing exists
            self.drawing_service.getDrawingById(request.drawingId)

        if request.roomId is not None:
            # Check if room exists
            self.room_service.get_room(request.roomId)

        relation_model = DrawingRoomRelationsMapper.to_domain_update_model(id, request)
        relation = self.domain_service.update_drawing_room_relation(relation_model)
        # Return non-expanded response for update operation
        return DrawingRoomRelationsMapper.to_application_response_dto(relation)

    def delete_drawing_room(self, id: str) -> None:
        """Delete a drawing-room relation"""
        self.domain_service.delete_drawing_room_relation(id)

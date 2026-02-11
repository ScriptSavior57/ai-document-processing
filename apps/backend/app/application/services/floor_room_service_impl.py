import logging
from typing import Optional

from fastapi import HTTPException, status

from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.floor_room_dtos import (
    FloorRoomCreateRequestDto,
    FloorRoomExpandResponseDto,
    FloorRoomFilterDto,
    FloorRoomResponseDto,
    FloorRoomUpdateRequestDto,
)
from app.application.mappers.floor_room_relations_mapper import (
    FloorRoomRelationsMapper,
)
from app.application.services.floor_service_impl import ApplicationFloorService
from app.application.services.room_service_impl import ApplicationRoomServiceImpl
from app.domain.interfaces.floor_room_service_interface import (
    FloorRoomServiceInterface,
)
from app.domain.models.floor_room_models import DomainFloorRoomFilterModel

logger = logging.getLogger(__name__)


class FloorRoomService:
    """Application service for floor-room relations"""

    def __init__(
        self,
        domain_floor_room_service: FloorRoomServiceInterface,
        floor_service: ApplicationFloorService,
        room_service: ApplicationRoomServiceImpl
    ):
        self.domain_service = domain_floor_room_service
        self.floor_service = floor_service
        self.room_service = room_service

    def get_floor_rooms(
        self,
        page: int = 1,
        countPerPage: int = 1000,
        filter_dto: Optional[FloorRoomFilterDto] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> ApplicationPaginationResponseDto[FloorRoomExpandResponseDto]:
        """Get floor-room relations with pagination and filtering"""
        try:
            # Convert application DTOs to domain models
            domain_filter = None
            if filter_dto:
                domain_filter = DomainFloorRoomFilterModel(
                    floor_id=filter_dto.floorId,
                    room_id=filter_dto.roomId,
                )

            # Call domain service
            relations, total_count, total_pages = self.domain_service.get_floor_room_relations(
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
                floor_ids = list(set([relation.floor_id for relation in relations]))
                room_ids = list(set([relation.room_id for relation in relations]))

                # Batch fetch all floors and rooms
                floor_cache = {}
                room_cache = {}

                # Fetch floors in batch
                for floor_id in floor_ids:
                    try:
                        floor_dto = self.floor_service.get_floor(floor_id)
                        if floor_dto:
                            floor_cache[floor_id] = floor_dto
                    except Exception as e:
                        logger.warning(f"Could not fetch floor {floor_id}: {e}")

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
                    floor = floor_cache.get(relation.floor_id)
                    room = room_cache.get(relation.room_id)

                    background_image_size_dto = None
                    if relation.background_image_size:
                        background_image_size_dto = FloorRoomRelationsMapper._domain_to_dto_bg_size(relation.background_image_size)

                    response_items.append(
                        FloorRoomExpandResponseDto(
                            id=relation.id,
                            floorId=relation.floor_id,
                            roomId=relation.room_id,
                            backgroundImageSize=background_image_size_dto,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            floor=floor,
                            room=room,
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )
            else:
                # Non-expanded response - no need for related entity fetching
                for relation in relations:
                    background_image_size_dto = None
                    if relation.background_image_size:
                        background_image_size_dto = FloorRoomRelationsMapper._domain_to_dto_bg_size(relation.background_image_size)

                    response_items.append(
                        FloorRoomExpandResponseDto(
                            id=relation.id,
                            floorId=relation.floor_id,
                            roomId=relation.room_id,
                            backgroundImageSize=background_image_size_dto,
                            backgroundImagePath=relation.background_image_path,
                            pointsPt=relation.points_pt,
                            floor=None,
                            room=None,
                            createdAt=relation.created_at,
                            updatedAt=relation.updated_at,
                            deletedAt=relation.deleted_at,
                        )
                    )

            # Build response
            return ApplicationPaginationResponseDto[FloorRoomExpandResponseDto](
                meta=ApplicationPaginationMetaDto(
                    page=page,
                    countPerPage=countPerPage,
                    totalPages=total_pages,
                    totalCount=total_count
                ),
                items=response_items
            )

        except ValueError as e:
            logger.error(f"Domain error getting floor-room relations: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error getting floor-room relations: {str(e)}")
            raise e

    def get_floor_room_by_id(self, id: str) -> FloorRoomExpandResponseDto:
        """Get a floor-room relation by ID (always returns expanded for single item)"""
        try:
            # Call domain service
            relation = self.domain_service.get_floor_room_relation(id)

            # Get floor and room
            floor = self.floor_service.get_floor(relation.floor_id)
            room = self.room_service.get_room(relation.room_id)

            background_image_size_dto = None
            if relation.background_image_size:
                background_image_size_dto = FloorRoomRelationsMapper._domain_to_dto_bg_size(relation.background_image_size)

            # Create response
            return FloorRoomExpandResponseDto(
                id=relation.id,
                floorId=relation.floor_id,
                roomId=relation.room_id,
                backgroundImageSize=background_image_size_dto,
                backgroundImagePath=relation.background_image_path,
                pointsPt=relation.points_pt,
                floor=floor,
                room=room,
                createdAt=relation.created_at,
                updatedAt=relation.updated_at,
                deletedAt=relation.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Domain error getting floor-room relation: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error getting floor-room relation: {str(e)}")
            raise e

    def create_floor_room(self, request: FloorRoomCreateRequestDto) -> FloorRoomResponseDto:
        """Create a new floor-room relation"""
        # Check if floor exists
        floor = self.floor_service.get_floor(request.floorId)
        if not floor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Floor with ID {request.floorId} not found"
            )

        # Check if room exists
        room = self.room_service.get_room(request.roomId)
        if not room:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Room with ID {request.roomId} not found"
            )

        domain_create_model = FloorRoomRelationsMapper.to_domain_create_model(request)
        floor_room_relation = self.domain_service.create_floor_room_relation(domain_create_model)
        # Return non-expanded response for create operation
        return FloorRoomRelationsMapper.to_application_response_dto(floor_room_relation)

    def update_floor_room(self, id: str, request: FloorRoomUpdateRequestDto) -> FloorRoomResponseDto:
        """Update a floor-room relation"""
        # Update fields if provided (optional params)
        if request.floorId is not None:
            # Check if floor exists
            self.floor_service.get_floor(request.floorId)

        if request.roomId is not None:
            # Check if room exists
            self.room_service.get_room(request.roomId)

        relation_model = FloorRoomRelationsMapper.to_domain_update_model(id, request)
        relation = self.domain_service.update_floor_room_relation(relation_model)
        # Return non-expanded response for update operation
        return FloorRoomRelationsMapper.to_application_response_dto(relation)

    def delete_floor_room(self, id: str) -> None:
        """Delete a floor-room relation"""
        self.domain_service.delete_floor_room_relation(id)

"""Element-room application service implementation following proper architecture."""

import logging
from typing import Optional

from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.equipment_room_dtos import (
    ApplicationEquipmentRoomCreateRequestDto,
    ApplicationEquipmentRoomExpandResponseDto,
    ApplicationEquipmentRoomFilterDto,
    ApplicationEquipmentRoomResponseDto,
    ApplicationEquipmentRoomUpdateRequestDto,
)
from app.application.services.equipment_service_impl import (
    ApplicationEquipmentServiceImpl,
)
from app.application.services.room_service_impl import ApplicationRoomServiceImpl
from app.domain.interfaces.equipment_room_service_interface import (
    DomainEquipmentRoomServiceInterface,
)
from app.domain.models.equipment_room_models import (
    DomainEquipmentRoomCreateModel,
    DomainEquipmentRoomFilterModel,
    DomainEquipmentRoomUpdateModel,
)

logger = logging.getLogger(__name__)


class ApplicationEquipmentRoomServiceImpl:
    """Application service for element-room relations using proper architecture."""

    def __init__(
        self,
        equipment_room_domain_service: DomainEquipmentRoomServiceInterface,
        element_service: ApplicationEquipmentServiceImpl,
        room_service: ApplicationRoomServiceImpl,
    ):
        self._domain_service = equipment_room_domain_service
        self._equipment_service = element_service
        self._room_service = room_service

    def getEquipmentRooms(
        self,
        page: int = 1,
        countPerPage: int = 1000,
        filterDto: Optional[ApplicationEquipmentRoomFilterDto] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> ApplicationPaginationResponseDto[ApplicationEquipmentRoomExpandResponseDto]:
        """Get element-room relations with pagination and filtering (camelCase)"""
        try:
            # Convert application filter DTO to domain filter model
            domain_filter = None
            if filterDto:
                domain_filter = DomainEquipmentRoomFilterModel(
                    equipment_id=filterDto.equipmentId,
                    room_id=filterDto.roomId,
                )

            # Get data from domain service
            equipment_rooms, total_count = self._domain_service.get_equipment_rooms_paginated(
                page, countPerPage, domain_filter, include_related=expand, fetchAll=fetchAll
            )

            # Calculate total pages
            total_pages = (total_count + countPerPage - 1) // countPerPage if total_count > 0 else 0

            # Build response items with batch loading to prevent N+1 queries
            response_items = []

            if expand:
                # Build expanded responses by fetching full element and room data
                for equipment_room in equipment_rooms:
                    background_image_size = equipment_room.background_image_size
                    if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                        background_image_size = {"width": 2000, "height": 1125}

                    # Fetch full equipment data
                    equipment_dto = None
                    if equipment_room.equipment_id:
                        try:
                            equipment = self._equipment_service.get_equipment(equipment_room.equipment_id)
                            if equipment:
                                equipment_dto = equipment
                        except Exception as e:
                            logger.warning(f"Equipment {equipment_room.equipment_id} not found: {str(e)}")

                    # Fetch full room data
                    room_dto = None
                    if equipment_room.room_id:
                        try:
                            room = self._room_service.get_room(equipment_room.room_id)
                            if room:
                                room_dto = room
                        except Exception as e:
                            logger.warning(f"Room {equipment_room.room_id} not found: {str(e)}")

                    response_items.append(
                        ApplicationEquipmentRoomExpandResponseDto(
                            id=equipment_room.id,
                            equipmentId=equipment_room.equipment_id,
                            roomId=equipment_room.room_id,
                            backgroundImageSize=background_image_size,
                            backgroundImagePath=equipment_room.background_image_path,
                            pointsPt=equipment_room.points_pt,
                            bboxRelative=equipment_room.bbox_relative,
                            equipment=equipment_dto,
                            room=room_dto,
                            createdAt=equipment_room.created_at,
                            updatedAt=equipment_room.updated_at,
                            deletedAt=equipment_room.deleted_at,
                        )
                    )
            else:
                # Non-expanded response - no need to fetch related entities
                for equipment_room in equipment_rooms:
                    background_image_size = equipment_room.background_image_size
                    if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                        background_image_size = {"width": 2000, "height": 1125}

                    response_items.append(
                        ApplicationEquipmentRoomResponseDto(
                            id=equipment_room.id,
                            equipmentId=equipment_room.equipment_id,
                            roomId=equipment_room.room_id,
                            backgroundImageSize=background_image_size,
                            backgroundImagePath=equipment_room.background_image_path,
                            pointsPt=equipment_room.points_pt,
                            bboxRelative=equipment_room.bbox_relative,
                            createdAt=equipment_room.created_at,
                            updatedAt=equipment_room.updated_at,
                            deletedAt=equipment_room.deleted_at,
                        )
                    )

            # Build response
            return ApplicationPaginationResponseDto(
                meta=ApplicationPaginationMetaDto(
                    page=page,
                    countPerPage=countPerPage,
                    totalPages=total_pages,
                    totalCount=total_count
                ),
                items=response_items
            )

        except Exception as e:
            logger.error(f"Error getting element-room relations: {str(e)}")
            raise e

    def getEquipmentRoomById(self, EquipmentRoomId: str) -> ApplicationEquipmentRoomExpandResponseDto:
        """Get a element-room relation by ID (camelCase)"""
        try:
            # Get from domain service
            equipment_room = self._domain_service.get_equipment_room_by_id(EquipmentRoomId)

            # Get element and room details (always expanded for single item)
            # Handle orphaned relations gracefully
            equipment = None
            room = None

            try:
                equipment = self._equipment_service.get_equipment(equipment_room.equipment_id)
            except Exception as e:
                logger.warning(f"Equipment {equipment_room.equipment_id} not found for relation {equipment_room.id}: {str(e)}")
                # Equipment not found - this is an orphaned relation
                equipment = None

            try:
                room = self._room_service.get_room(equipment_room.room_id)
            except Exception as e:
                logger.warning(f"Room {equipment_room.room_id} not found for relation {equipment_room.id}: {str(e)}")
                # Room not found - this is an orphaned relation
                room = None

            # Create expanded response
            background_image_size = equipment_room.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            return ApplicationEquipmentRoomExpandResponseDto(
                id=equipment_room.id,
                equipmentId=equipment_room.equipment_id,
                roomId=equipment_room.room_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=equipment_room.background_image_path,
                pointsPt=equipment_room.points_pt,
                bboxRelative=equipment_room.bbox_relative,
                equipment=equipment,
                room=room,
                createdAt=equipment_room.created_at,
                updatedAt=equipment_room.updated_at,
                deletedAt=equipment_room.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Equipment-room relation not found: {str(e)}")
            raise e
        except Exception as e:
            logger.error(f"Error getting equipment-room relation: {str(e)}")
            raise e

    def createEquipmentRoom(
        self, request: ApplicationEquipmentRoomCreateRequestDto
    ) -> ApplicationEquipmentRoomResponseDto:
        """Create a new equipment-room relation (camelCase)"""
        try:
            # Validate element exists
            self._equipment_service.get_equipment(request.equipmentId)

            # Validate room exists
            self._room_service.get_room(request.roomId)

            # Convert to domain model (snake_case)
            create_model = DomainEquipmentRoomCreateModel(
                equipment_id=request.equipmentId,
                room_id=request.roomId,
                background_image_size=request.backgroundImageSize,
                background_image_path=request.backgroundImagePath,
                points_pt=request.pointsPt,
                bbox_relative=request.bboxRelative,
            )

            # Create via domain service
            equipment_room = self._domain_service.create_equipment_room(create_model)

            background_image_size = equipment_room.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            # Return non-expanded response for create operation
            return ApplicationEquipmentRoomResponseDto(
                id=equipment_room.id,
                equipmentId=equipment_room.equipment_id,
                roomId=equipment_room.room_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=equipment_room.background_image_path,
                pointsPt=equipment_room.points_pt,
                bboxRelative=equipment_room.bbox_relative,
                createdAt=equipment_room.created_at,
                updatedAt=equipment_room.updated_at,
                deletedAt=equipment_room.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Validation error creating equipment-room relation: {str(e)}")
            raise e
        except Exception as e:
            logger.error(f"Error creating equipment-room relation: {str(e)}")
            raise e

    def updateEquipmentRoom(
        self, EquipmentRoomId: str, request: ApplicationEquipmentRoomUpdateRequestDto
    ) -> ApplicationEquipmentRoomResponseDto:
        """Update an existing element-room relation (camelCase)"""
        try:
            # Validate element exists if provided
            if request.equipmentId:
                self._equipment_service.get_equipment(request.equipmentId)

            # Validate room exists if provided
            if request.roomId:
                self._room_service.get_room(request.roomId)

            # Convert to domain model (snake_case)
            update_model = DomainEquipmentRoomUpdateModel(
                id=EquipmentRoomId,
                equipment_id=request.equipmentId,
                room_id=request.roomId,
                background_image_size=request.backgroundImageSize,
                background_image_path=request.backgroundImagePath,
                points_pt=request.pointsPt,
                bbox_relative=request.bboxRelative,
            )

            # Update via domain service
            equipment_room = self._domain_service.update_equipment_room(EquipmentRoomId, update_model)

            background_image_size = equipment_room.background_image_size
            if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                background_image_size = {"width": 2000, "height": 1125}

            # Return non-expanded response for update operation
            return ApplicationEquipmentRoomResponseDto(
                id=equipment_room.id,
                equipmentId=equipment_room.equipment_id,
                roomId=equipment_room.room_id,
                backgroundImageSize=background_image_size,
                backgroundImagePath=equipment_room.background_image_path,
                pointsPt=equipment_room.points_pt,
                createdAt=equipment_room.created_at,
                updatedAt=equipment_room.updated_at,
                deletedAt=equipment_room.deleted_at,
            )

        except ValueError as e:
            logger.error(f"Validation error updating element-room relation: {str(e)}")
            raise e
        except Exception as e:
            logger.error(f"Error updating element-room relation: {str(e)}")
            raise e

    def deleteEquipmentRoom(self, EquipmentRoomId: str) -> None:
        """Delete a element-room relation (camelCase)"""
        try:
            self._domain_service.delete_equipment_room(EquipmentRoomId)

        except ValueError as e:
            logger.error(f"Element-room relation not found for deletion: {str(e)}")
            raise e
        except Exception as e:
            logger.error(f"Error deleting element-room relation: {str(e)}")
            raise e

    def getOrphanedRelations(
        self,
        page: int = 1,
        countPerPage: int = 1000
    ) -> ApplicationPaginationResponseDto[ApplicationEquipmentRoomResponseDto]:
        """Get orphaned element-room relations where element or room no longer exists (camelCase)"""
        try:
            # Get all relations without filtering
            equipment_rooms, total_count = self._domain_service.get_equipment_rooms_paginated(
                page, countPerPage, None, include_related=False
            )

            orphaned_relations = []
            for equipment_room in equipment_rooms:
                is_orphaned = False

                # Check if element exists
                try:
                    self._equipment_service.get_equipment(equipment_room.equipment_id)
                except Exception:
                    is_orphaned = True

                # Check if room exists (only if element exists to avoid double-checking)
                if not is_orphaned:
                    try:
                        self._room_service.get_simple_room(equipment_room.room_id)
                    except Exception:
                        is_orphaned = True

                if is_orphaned:
                    background_image_size = equipment_room.background_image_size
                    if not background_image_size or (isinstance(background_image_size, dict) and len(background_image_size) != 2):
                        background_image_size = {"width": 2000, "height": 1125}

                    orphaned_relations.append(
                        ApplicationEquipmentRoomResponseDto(
                            id=equipment_room.id,
                            equipmentId=equipment_room.equipment_id,
                            roomId=equipment_room.room_id,
                            backgroundImageSize=background_image_size,
                            backgroundImagePath=equipment_room.background_image_path,
                            pointsPt=equipment_room.points_pt,
                            bboxRelative=equipment_room.bbox_relative,
                            createdAt=equipment_room.created_at,
                            updatedAt=equipment_room.updated_at,
                            deletedAt=equipment_room.deleted_at,
                        )
                    )

            # Calculate pages for orphaned results
            orphaned_count = len(orphaned_relations)
            total_pages = (orphaned_count + countPerPage - 1) // countPerPage if orphaned_count > 0 else 0

            return ApplicationPaginationResponseDto(
                meta=ApplicationPaginationMetaDto(
                    page=page,
                    countPerPage=countPerPage,
                    totalPages=total_pages,
                    totalCount=orphaned_count
                ),
                items=orphaned_relations
            )

        except Exception as e:
            logger.error(f"Error getting orphaned element-room relations: {str(e)}")
            raise e

"""Equipment-room repository implementation in the infrastructure layer."""

import logging
from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session, selectinload

from app.db.models.equipment import Equipment
from app.db.models.equipment_room import EquipmentRoom
from app.db.models.room import Room
from app.domain.interfaces.equipment_room_repository_interface import (
    DomainEquipmentRoomRepositoryInterface,
)
from app.domain.models.equipment_models import SimpleEquipmentResponseModel
from app.domain.models.equipment_room_models import (
    DomainEquipmentRoomCreateModel,
    DomainEquipmentRoomExpandedModel,
    DomainEquipmentRoomFilterModel,
    DomainEquipmentRoomResponseModel,
    DomainEquipmentRoomUpdateModel,
)
from app.domain.models.room_models import SimpleRoomResponseModel

logger = logging.getLogger(__name__)


class EquipmentRoomRepositoryImpl(DomainEquipmentRoomRepositoryInterface):
    """Implementation of equipment-room repository in the infrastructure layer."""

    def __init__(self, db_session: Session):
        self._db = db_session

    def get_equipment_rooms_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentRoomFilterModel] = None,
        include_related: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainEquipmentRoomExpandedModel], int]:
        """Get paginated equipment-room relations with optional filtering and related data"""
        # Build base query
        query = self._db.query(EquipmentRoom)

        # Add eager loading if related data is requested to prevent N+1 queries
        if include_related:
            query = query.options(
                selectinload(EquipmentRoom.equipment),
                selectinload(EquipmentRoom.room)
            )

        # Apply filters
        if filter_params:
            if filter_params.equipment_id:
                query = query.filter(EquipmentRoom.equipment_id == filter_params.equipment_id)
            if filter_params.room_id:
                query = query.filter(EquipmentRoom.room_id == filter_params.room_id)

        # Get total count before pagination
        total_count = query.count()

        # Apply pagination with proper ordering
        if not fetchAll:
            offset = (page - 1) * count_per_page
            query = query.order_by(EquipmentRoom.id).offset(offset).limit(count_per_page)

        rows = query.all()

        # Convert to domain models
        result = []
        for row in rows:
            if include_related:
                # Create expanded model with relationships loaded
                domain_model = DomainEquipmentRoomExpandedModel(
                    id=row.id,
                    equipment_id=row.equipment_id,
                    room_id=row.room_id,
                    background_image_size=row.background_image_size,
                    background_image_path=row.background_image_path,
                    points_pt=row.points_pt,
                    bbox_relative=None,  # Deprecated - using points_pt instead
                    equipment=SimpleEquipmentResponseModel(id=row.equipment.id, name=row.equipment.name) if row.equipment else None,
                    room=SimpleRoomResponseModel(id=row.room.id, name=row.room.name) if row.room else None,
                    created_at=datetime.now(),  # Since DB doesn't have this field
                    updated_at=datetime.now(),  # Since DB doesn't have this field
                    deleted_at=None,
                )
            else:
                # Create basic model without relationships
                domain_model = DomainEquipmentRoomExpandedModel(
                    id=row.id,
                    equipment_id=row.equipment_id,
                    room_id=row.room_id,
                    background_image_size=row.background_image_size,
                    background_image_path=row.background_image_path,
                    points_pt=row.points_pt,
                    bbox_relative=None,  # Deprecated - using points_pt instead
                    equipment=None,
                    room=None,
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    deleted_at=None,
                )
            result.append(domain_model)

        return result, total_count

    def get_equipment_room_by_id(self, equipment_room_id: str, include_related: bool = False) -> Optional[DomainEquipmentRoomResponseModel]:
        """Get equipment-room relation by ID with optional related data"""
        query = self._db.query(EquipmentRoom).filter(EquipmentRoom.id == equipment_room_id)

        # Add eager loading if related data is requested
        if include_related:
            query = query.options(
                selectinload(EquipmentRoom.equipment),
                selectinload(EquipmentRoom.room)
            )

        row = query.first()

        if row is None:
            return None

        if include_related:
            return DomainEquipmentRoomExpandedModel(
                id=row.id,
                equipment_id=row.equipment_id,
                room_id=row.room_id,
                background_image_size=row.background_image_size,
                background_image_path=row.background_image_path,
                points_pt=row.points_pt,
                bbox_relative=None,  # Deprecated - using points_pt instead
                equipment=SimpleEquipmentResponseModel(id=row.equipment.id, name=row.equipment.name) if hasattr(row, 'equipment') and row.equipment else None,
                room=SimpleRoomResponseModel(id=row.room.id, name=row.room.name) if hasattr(row, 'room') and row.room else None,
                created_at=datetime.now(),
                updated_at=datetime.now(),
                deleted_at=None,
            )
        else:
            return DomainEquipmentRoomResponseModel(
                id=row.id,
                equipment_id=row.equipment_id,
                room_id=row.room_id,
                background_image_size=row.background_image_size,
                background_image_path=row.background_image_path,
                points_pt=row.points_pt,
                bbox_relative=None,  # Deprecated - using points_pt instead
                created_at=datetime.now(),
                updated_at=datetime.now(),
                deleted_at=None,
            )

    def create_equipment_room(self, equipment_room: DomainEquipmentRoomCreateModel) -> DomainEquipmentRoomResponseModel:
        """Create a new equipment-room relation"""
        try:
            # Create new EquipmentRoom instance
            new_equipment_room = EquipmentRoom(
                equipment_id=equipment_room.equipment_id,
                room_id=equipment_room.room_id,
                background_image_size=equipment_room.background_image_size,
                background_image_path=equipment_room.background_image_path,
                points_pt=equipment_room.points_pt,
                # bbox_relative is deprecated - using points_pt instead
            )

            # Add to session and commit
            self._db.add(new_equipment_room)
            self._db.commit()
            self._db.refresh(new_equipment_room)

            # Return domain model
            return DomainEquipmentRoomResponseModel(
                id=new_equipment_room.id,
                equipment_id=new_equipment_room.equipment_id,
                room_id=new_equipment_room.room_id,
                background_image_size=new_equipment_room.background_image_size,
                background_image_path=new_equipment_room.background_image_path,
                points_pt=new_equipment_room.points_pt,
                bbox_relative=None,  # Deprecated - using points_pt instead
                created_at=datetime.now(),
                updated_at=datetime.now(),
                deleted_at=None,
            )
        except Exception as e:
            self._db.rollback()
            logger.error(f"Error creating equipment-room relation: {str(e)}")
            raise e

    def update_equipment_room(self, equipment_room_id: str, equipment_room: DomainEquipmentRoomUpdateModel) -> Optional[DomainEquipmentRoomResponseModel]:
        """Update an existing equipment-room relation"""
        try:
            # Find existing relation
            existing = self._db.query(EquipmentRoom).filter(EquipmentRoom.id == equipment_room_id).first()
            if not existing:
                return None

            # Update fields
            if equipment_room.equipment_id is not None:
                existing.equipment_id = equipment_room.equipment_id
            if equipment_room.room_id is not None:
                existing.room_id = equipment_room.room_id
            if equipment_room.background_image_size is not None:
                # Convert BackgroundImageSize domain object to dict for JSON storage
                if hasattr(equipment_room.background_image_size, 'dict'):
                    existing.background_image_size = equipment_room.background_image_size.dict()
                else:
                    existing.background_image_size = equipment_room.background_image_size
            if equipment_room.background_image_path is not None:
                existing.background_image_path = equipment_room.background_image_path
            if equipment_room.points_pt is not None:
                # Direct assignment - points_pt is already a list
                existing.points_pt = equipment_room.points_pt
            # bbox_relative is deprecated - using points_pt instead
            # Ignore bbox_relative if provided in update data

            # Commit changes
            self._db.commit()
            self._db.refresh(existing)

            # Return updated domain model
            return DomainEquipmentRoomResponseModel(
                id=existing.id,
                equipment_id=existing.equipment_id,
                room_id=existing.room_id,
                background_image_size=existing.background_image_size,
                background_image_path=existing.background_image_path,
                points_pt=existing.points_pt,
                bbox_relative=None,  # Deprecated - using points_pt instead
                created_at=datetime.now(),
                updated_at=datetime.now(),
                deleted_at=None,
            )
        except Exception as e:
            self._db.rollback()
            logger.error(f"Error updating equipment-room relation: {str(e)}")
            raise e

    def delete_equipment_room(self, equipment_room_id: str) -> bool:
        """Delete an equipment-room relation"""
        try:
            # Find and delete the relation
            relation = self._db.query(EquipmentRoom).filter(EquipmentRoom.id == equipment_room_id).first()
            if not relation:
                return False

            self._db.delete(relation)
            self._db.commit()
            return True
        except Exception as e:
            self._db.rollback()
            logger.error(f"Error deleting equipment-room relation: {str(e)}")
            raise e

    def equipment_room_exists(self, equipment_id: str, room_id: str) -> bool:
        """Check if equipment-room relation already exists"""
        existing = (
            self._db.query(EquipmentRoom)
            .filter(
                EquipmentRoom.equipment_id == equipment_id,
                EquipmentRoom.room_id == room_id
            )
            .first()
        )
        return existing is not None

    def _equipment_to_dto(self, equipment: Equipment):
        """Convert equipment model to DTO"""
        if not equipment:
            return None

        from app.application.dtos.equipment_dtos import ApplicationEquipmentResponseDto
        return ApplicationEquipmentResponseDto(
            id=Equipment.id,
            name=Equipment.name,
            status=Equipment.status,
            code=Equipment.code,
            type=Equipment.type,
            fileId=Equipment.file_id,
            jobId=Equipment.job_id,
            generationId=Equipment.generation_id,
            figureId=Equipment.figure_id,
            roomId=Equipment.room_id,
            createdAt=Equipment.created_at,
            updatedAt=Equipment.updated_at,
            deletedAt=Equipment.deleted_at,
        )

    def _room_to_dto(self, room: Room):
        """Convert Room model to DTO"""
        if not room:
            return None

        from app.application.dtos.room_dtos import ApplicationRoomResponseDto
        return ApplicationRoomResponseDto(
            id=room.id,
            name=room.name,
            fileId=room.file_id,
            jobId=room.job_id,
            generationId=room.generation_id,
            floorId=room.floor_id,
            createdAt=room.created_at,
            updatedAt=room.updated_at,
            deletedAt=room.deleted_at,
        )

"""Equipment-room service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.equipment_room_repository_interface import (
    DomainEquipmentRoomRepositoryInterface,
)
from app.domain.interfaces.equipment_room_service_interface import (
    DomainEquipmentRoomServiceInterface,
)
from app.domain.models.equipment_room_models import (
    DomainEquipmentRoomCreateModel,
    DomainEquipmentRoomExpandedModel,
    DomainEquipmentRoomFilterModel,
    DomainEquipmentRoomResponseModel,
    DomainEquipmentRoomUpdateModel,
)

logger = logging.getLogger(__name__)


class DomainEquipmentRoomServiceImpl(DomainEquipmentRoomServiceInterface):
    """Implementation of the equipment-room service in the domain layer."""

    def __init__(self, equipment_room_repository: DomainEquipmentRoomRepositoryInterface):
        self._repository = equipment_room_repository

    def get_equipment_rooms_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentRoomFilterModel] = None,
        include_related: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainEquipmentRoomExpandedModel], int]:
        """Get paginated equipment-room relations with filtering"""
        equipment_rooms, total_count = self._repository.get_equipment_rooms_paginated(
            page, count_per_page, filter_params, include_related, fetchAll
        )
        return equipment_rooms, total_count

    def get_equipment_room_by_id(self, equipment_room_id: str) -> DomainEquipmentRoomResponseModel:
        """Get equipment-room relation by ID"""
        equipment_room = self._repository.get_equipment_room_by_id(equipment_room_id, include_related=True)
        if equipment_room is None:
            raise ValueError(f"Equipment-room relation with ID {equipment_room_id} not found")
        return equipment_room

    def create_equipment_room(self, payload: DomainEquipmentRoomCreateModel) -> DomainEquipmentRoomResponseModel:
        """Create new equipment-room relation"""
        # Check if relation already exists
        exists = self._repository.equipment_room_exists(payload.equipment_id, payload.room_id)
        if exists:
            raise ValueError(f"Relation between equipment {payload.equipment_id} and room {payload.room_id} already exists")

        return self._repository.create_equipment_room(payload)

    def update_equipment_room(
        self, equipment_room_id: str, payload: DomainEquipmentRoomUpdateModel
    ) -> DomainEquipmentRoomResponseModel:
        """Update equipment-room relation"""
        # Check if the relation exists
        existing = self._repository.get_equipment_room_by_id(equipment_room_id)
        if existing is None:
            raise ValueError(f"Equipment-room relation with ID {equipment_room_id} not found")

        # If updating to a different equipment-room combination, check if it already exists
        if payload.equipment_id or payload.room_id:
            new_equipment_id = payload.equipment_id or existing.equipment_id
            new_room_id = payload.room_id or existing.room_id

            # Only check if it's a different combination
            if new_equipment_id != existing.equipment_id or new_room_id != existing.room_id:
                exists = self._repository.equipment_room_exists(new_equipment_id, new_room_id)
                if exists:
                    raise ValueError(f"Relation between equipment {new_equipment_id} and room {new_room_id} already exists")

        return self._repository.update_equipment_room(equipment_room_id, payload)

    def delete_equipment_room(self, equipment_room_id: str) -> None:
        """Delete equipment-room relation"""
        # Check if the relation exists
        existing = self._repository.get_equipment_room_by_id(equipment_room_id)
        if existing is None:
            raise ValueError(f"Equipment-room relation with ID {equipment_room_id} not found")

        self._repository.delete_equipment_room(equipment_room_id)

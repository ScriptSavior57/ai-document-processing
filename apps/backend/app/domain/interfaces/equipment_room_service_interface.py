from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.equipment_room_models import (
    DomainEquipmentRoomCreateModel,
    DomainEquipmentRoomExpandedModel,
    DomainEquipmentRoomFilterModel,
    DomainEquipmentRoomResponseModel,
    DomainEquipmentRoomUpdateModel,
)


class DomainEquipmentRoomServiceInterface(ABC):
    """Interface for equipment-room domain service"""

    @abstractmethod
    def get_equipment_rooms_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentRoomFilterModel] = None,
        include_related: bool = False
    ) -> Tuple[List[DomainEquipmentRoomExpandedModel], int]:
        """Get paginated equipment-room relations with filtering"""
        pass

    @abstractmethod
    def get_equipment_room_by_id(self, equipment_room_id: str) -> DomainEquipmentRoomResponseModel:
        """Get equipment-room relation by ID"""
        pass

    @abstractmethod
    def create_equipment_room(self, payload: DomainEquipmentRoomCreateModel) -> DomainEquipmentRoomResponseModel:
        """Create new equipment-room relation"""
        pass

    @abstractmethod
    def update_equipment_room(
        self, equipment_room_id: str, payload: DomainEquipmentRoomUpdateModel
    ) -> DomainEquipmentRoomResponseModel:
        """Update equipment-room relation"""
        pass

    @abstractmethod
    def delete_equipment_room(self, equipment_room_id: str) -> None:
        """Delete equipment-room relation"""
        pass

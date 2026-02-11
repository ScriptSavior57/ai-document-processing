from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.equipment_room_models import (
    DomainEquipmentRoomCreateModel,
    DomainEquipmentRoomFilterModel,
    DomainEquipmentRoomResponseModel,
    DomainEquipmentRoomUpdateModel,
)


class DomainEquipmentRoomRepositoryInterface(ABC):
    """Interface for equipment-room repository"""

    @abstractmethod
    def get_equipment_rooms_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentRoomFilterModel] = None,
        include_related: bool = False
    ) -> Tuple[List[DomainEquipmentRoomResponseModel], int]:
        """Get paginated equipment-room relations with optional filtering and related data"""
        pass

    @abstractmethod
    def get_equipment_room_by_id(self, equipment_room_id: str, include_related: bool = False) -> Optional[DomainEquipmentRoomResponseModel]:
        """Get equipment-room relation by ID with optional related data"""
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

    @abstractmethod
    def equipment_room_exists(self, equipment_id: str, room_id: str) -> bool:
        """Check if equipment-room relation already exists"""
        pass

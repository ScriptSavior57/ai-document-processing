
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.floor_room_models import (
    DomainFloorRoomCreateModel,
    DomainFloorRoomFilterModel,
    DomainFloorRoomResponseModel,
    DomainFloorRoomUpdateModel,
)


class FloorRoomRelationsRepository(ABC):
    """Abstract base class for floor-room relations repository."""

    @abstractmethod
    def get_by_id(self, floor_room_relation_id: str) -> Optional[DomainFloorRoomResponseModel]:
        pass

    @abstractmethod
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filter_params: Optional[DomainFloorRoomFilterModel] = None,
    ) -> Tuple[List[DomainFloorRoomResponseModel], int]:
        pass

    @abstractmethod
    def create(self, floor_room_data: DomainFloorRoomCreateModel) -> DomainFloorRoomResponseModel:
        pass

    @abstractmethod
    def update(self, floor_room_data: DomainFloorRoomUpdateModel) -> DomainFloorRoomResponseModel:
        pass

    @abstractmethod
    def delete(self, floor_room_relation_id: str) -> bool:
        pass

    @abstractmethod
    def get_by_floor_id(self, floor_id: str) -> List[DomainFloorRoomResponseModel]:
        pass

    @abstractmethod
    def get_by_room_id(self, room_id: str) -> List[DomainFloorRoomResponseModel]:
        pass

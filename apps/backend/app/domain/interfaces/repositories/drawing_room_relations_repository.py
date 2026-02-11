
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_room_models import (
    DomainDrawingRoomCreateModel,
    DomainDrawingRoomFilterModel,
    DomainDrawingRoomResponseModel,
    DomainDrawingRoomUpdateModel,
)


class DrawingRoomRelationsRepository(ABC):
    """Abstract base class for drawing-room relations repository."""

    @abstractmethod
    def get_by_id(self, drawing_room_relation_id: str) -> Optional[DomainDrawingRoomResponseModel]:
        pass

    @abstractmethod
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filter_params: Optional[DomainDrawingRoomFilterModel] = None,
    ) -> Tuple[List[DomainDrawingRoomResponseModel], int]:
        pass

    @abstractmethod
    def create(self, drawing_room_data: DomainDrawingRoomCreateModel) -> DomainDrawingRoomResponseModel:
        pass

    @abstractmethod
    def update(self, drawing_room_data: DomainDrawingRoomUpdateModel) -> DomainDrawingRoomResponseModel:
        pass

    @abstractmethod
    def delete(self, drawing_room_relation_id: str) -> bool:
        pass

    @abstractmethod
    def get_by_drawing_id(self, drawing_id: str) -> List[DomainDrawingRoomResponseModel]:
        pass

    @abstractmethod
    def get_by_room_id(self, room_id: str) -> List[DomainDrawingRoomResponseModel]:
        pass

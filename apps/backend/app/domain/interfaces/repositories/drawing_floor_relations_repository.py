
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_floor_models import (
    DomainDrawingFloorCreateModel,
    DomainDrawingFloorFilterModel,
    DomainDrawingFloorResponseModel,
    DomainDrawingFloorUpdateModel,
)


class DrawingFloorRelationsRepository(ABC):
    """Abstract base class for drawing-floor relations repository."""

    @abstractmethod
    def get_by_id(self, drawing_floor_relation_id: str) -> Optional[DomainDrawingFloorResponseModel]:
        pass

    @abstractmethod
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filter_params: Optional[DomainDrawingFloorFilterModel] = None,
    ) -> Tuple[List[DomainDrawingFloorResponseModel], int]:
        pass

    @abstractmethod
    def create(self, drawing_floor_data: DomainDrawingFloorCreateModel) -> DomainDrawingFloorResponseModel:
        pass

    @abstractmethod
    def update(self, drawing_floor_data: DomainDrawingFloorUpdateModel) -> DomainDrawingFloorResponseModel:
        pass

    @abstractmethod
    def delete(self, drawing_floor_relation_id: str) -> bool:
        pass

    @abstractmethod
    def get_by_drawing_id(self, drawing_id: str) -> List[DomainDrawingFloorResponseModel]:
        pass

    @abstractmethod
    def get_by_floor_id(self, floor_id: str) -> List[DomainDrawingFloorResponseModel]:
        pass

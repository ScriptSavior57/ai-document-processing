from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.table_figure_models import (
    DomainTableFigureCreateModel,
    DomainTableFigureFilterModel,
    DomainTableFigureResponseModel,
    DomainTableFigureUpdateModel,
)


class TableFigureRepositoryInterface(ABC):
    """Interface for TableFigure repository"""

    @abstractmethod
    def get_by_id(self, table_figure_id: str) -> Optional[DomainTableFigureResponseModel]:
        """Get table_figure by ID"""
        pass

    @abstractmethod
    def get_all(self) -> List[DomainTableFigureResponseModel]:
        """Get all table_figures"""
        pass

    @abstractmethod
    def get_paginated(
        self, page: int, count_per_page: int, filter_params: Optional[DomainTableFigureFilterModel] = None
    ) -> Tuple[List[DomainTableFigureResponseModel], int]:
        """
        Get table_figures with pagination and optional filtering.
        Returns a tuple of (table_figures, total_count)
        """
        pass

    @abstractmethod
    def create(self, table_figure_data: DomainTableFigureCreateModel) -> DomainTableFigureResponseModel:
        """Create a new table_figure"""
        pass

    @abstractmethod
    def update(self, table_figure_data: DomainTableFigureUpdateModel) -> DomainTableFigureResponseModel:
        """Update an existing table_figure"""
        pass

    @abstractmethod
    def delete(self, table_figure_id: str) -> None:
        """Soft delete a table_figure by ID"""
        pass

    @abstractmethod
    def hard_delete(self, table_figure_id: str) -> None:
        """Hard delete a table_figure by ID"""
        pass

from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.table_figure_models import (
    DomainTableFigureCreateModel,
    DomainTableFigureFilterModel,
    DomainTableFigureResponseModel,
    DomainTableFigureUpdateModel,
)


class TableFigureServiceInterface(ABC):
    """Interface for TableFigure service"""

    @abstractmethod
    def get_table_figures(
        self, page: int, count_per_page: int, filter_params: Optional[DomainTableFigureFilterModel] = None
    ) -> Tuple[List[DomainTableFigureResponseModel], int]:
        """
        Get paginated table_figures.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters

        Returns:
            Tuple of (list of table_figure domain models, total count)
        """
        pass

    @abstractmethod
    def get_table_figure(self, table_figure_id: str) -> DomainTableFigureResponseModel:
        """
        Get table_figure by ID.

        Args:
            table_figure_id: ID of the table_figure to retrieve

        Returns:
            TableFigure domain model
        """
        pass

    @abstractmethod
    def create_table_figure(
        self, table_figure_data: DomainTableFigureCreateModel
    ) -> DomainTableFigureResponseModel:
        """
        Create a new table_figure.

        Args:
            table_figure_data: Domain model with table_figure creation data

        Returns:
            Created table_figure as domain model
        """
        pass

    @abstractmethod
    def update_table_figure(
        self, table_figure_data: DomainTableFigureUpdateModel
    ) -> DomainTableFigureResponseModel:
        """
        Update an existing table_figure.

        Args:
            table_figure_data: Domain model with table_figure update data

        Returns:
            Updated table_figure as domain model
        """
        pass

    @abstractmethod
    def delete_table_figure(self, table_figure_id: str) -> None:
        """
        Delete a table_figure by ID (soft delete).

        Args:
            table_figure_id: ID of the table_figure to delete
        """
        pass

    @abstractmethod
    def export_table_figures_by_job_id(self, job_id: str) -> List[DomainTableFigureResponseModel]:
        """
        Export all table_figures for a specific job

        Args:
            job_id: The ID of the job to export table_figures for

        Returns:
            List of all table_figures for the job
        """
        pass

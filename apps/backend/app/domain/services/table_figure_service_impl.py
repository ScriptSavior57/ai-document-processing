"""TableFigure service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.table_figure_repository_interface import (
    TableFigureRepositoryInterface,
)
from app.domain.interfaces.table_figure_service_interface import (
    TableFigureServiceInterface,
)
from app.domain.models.table_figure_models import (
    DomainTableFigureCreateModel,
    DomainTableFigureFilterModel,
    DomainTableFigureResponseModel,
    DomainTableFigureUpdateModel,
)

logger = logging.getLogger(__name__)


class DomainTableFigureServiceImpl(TableFigureServiceInterface):
    """Implementation of the table_figure service in the domain layer."""

    def __init__(
        self,
        table_figure_repository: TableFigureRepositoryInterface,
    ):
        self._table_figure_repository = table_figure_repository

    def get_table_figures(
        self, page: int, count_per_page: int, filter_params: Optional[DomainTableFigureFilterModel] = None
    ) -> Tuple[List[DomainTableFigureResponseModel], int]:
        """
        Get paginated figures.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters

        Returns:
            Tuple of (list of figure domain models, total count)

        Raises:
            ValueError: If figures not found
        """
        table_figures, total_count = self._table_figure_repository.get_paginated(
            page=page,
            count_per_page=count_per_page,
            filter_params=filter_params
        )

        if table_figures is None:
            raise ValueError("TableFigures not found")

        return table_figures, total_count

    def get_table_figure(self, id: str) -> DomainTableFigureResponseModel:
        """
        Get table_figure by ID.

        Args:
            id: ID of the table_figure to retrieve

        Returns:
            TableFigure domain model

        Raises:
            ValueError: If table_figure not found
        """
        table_figure = self._table_figure_repository.get_by_id(id)
        if table_figure is None:
            raise ValueError(f"TableFigure with ID {id} not found")
        return table_figure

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
        return self._table_figure_repository.create(table_figure_data)

    def update_table_figure(
        self, table_figure_data: DomainTableFigureUpdateModel
    ) -> DomainTableFigureResponseModel:
        """
        Update an existing table_figure.

        Args:
            table_figure_data: Domain model with table_figure update data

        Returns:
            Updated table_figure as domain model

        Raises:
            ValueError: If table_figure not found
        """
        # First check if table_figure exists
        table_figure = self._table_figure_repository.get_by_id(table_figure_data.id)
        if table_figure is None:
            raise ValueError(f"TableFigure with ID {table_figure_data.id} not found")

        return self._table_figure_repository.update(table_figure_data)

    def delete_table_figure(self, id: str) -> None:
        """
        Delete a table_figure by ID (soft delete).

        Args:
            id: ID of the table_figure to delete

        Raises:
            ValueError: If table_figure not found
        """
        # First check if table_figure exists
        table_figure = self._table_figure_repository.get_by_id(id)
        if table_figure is None:
            raise ValueError(f"TableFigure with ID {id} not found")

        self._table_figure_repository.delete(id)

    def soft_delete_table_figure(self, id: str) -> None:
        """
        Soft delete a table_figure by setting its deleted_at timestamp.

        Args:
            id: ID of the table_figure to soft delete

        Raises:
            ValueError: If table_figure not found
        """
        # First check if table_figure exists
        table_figure = self._table_figure_repository.get_by_id(id)
        if table_figure is None:
            raise ValueError(f"TableFigure with ID {id} not found")

        self._table_figure_repository.soft_delete(id)

    def export_table_figures_by_job_id(self, job_id: str) -> List[DomainTableFigureResponseModel]:
        """Export all table_figures for a specific job"""
        # Create filter with job_id
        filter_params = DomainTableFigureFilterModel(job_id=job_id)

        # Use the existing get_table_figures method with job_id filter
        # Set a high count_per_page to get all table_figures for the job
        table_figures, _ = self._table_figure_repository.get_paginated(
            page=1,
            count_per_page=10000,  # Large number to get all table_figures
            filter_params=filter_params
        )
        return table_figures

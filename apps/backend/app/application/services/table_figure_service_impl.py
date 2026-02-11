import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.application.dtos.table_figure_dtos import (
    ApplicationTableFigureCreateRequestDto,
    ApplicationTableFigureExpandResponseDto,
    ApplicationTableFigureExportResponseDto,
    ApplicationTableFigurePaginatedResponseDto,
    ApplicationTableFigureResponseDto,
    ApplicationTableFigureUpdateRequestDto,
)
from app.application.mappers.table_figure_mapper import TableFigureMapper
from app.domain.interfaces.table_figure_service_interface import (
    TableFigureServiceInterface,
)
from app.domain.services.table_figure_service_impl import DomainTableFigureServiceImpl
from app.infrastructure.repositories.table_figure_repository_impl import (
    TableFigureRepositoryImpl,
)

logger = logging.getLogger(__name__)


class ApplicationTableFigureServiceInterface:
    """Interface for the table_figure service in the application layer."""

    def get_table_figures(
        self,
        page: int,
        countPerPage: int,
        search: Optional[str] = None,
        type: Optional[str] = None,
        jobId: Optional[str] = None,
        generationId: Optional[str] = None,
        deleted: Optional[bool] = False,
        expand: Optional[bool] = False  # Keep parameter but ignore it
    ) -> ApplicationTableFigurePaginatedResponseDto:
        """
        Get paginated table_figures with optional filtering.

        Args:
            page: Page number (1-indexed)
            countPerPage: Number of items per page
            search: Optional search by name
            type: Optional filter by type
            jobId: Optional filter by job ID
            generationId: Optional filter by generation ID
            deleted: Whether to include deleted items
            expand: Ignored parameter (kept for API compatibility)

        Returns:
            Paginated response DTO with metadata
        """
        pass

    def get_table_figure(self, table_figure_id: str) -> ApplicationTableFigureExpandResponseDto:
        """
        Get table_figure by ID.

        Args:
            table_figure_id: ID of the table_figure to retrieve

        Returns:
            TableFigure response DTO (using expand DTO for backward compatibility)
        """
        pass

    def create_table_figure(
        self, payload: ApplicationTableFigureCreateRequestDto
    ) -> ApplicationTableFigureResponseDto:
        """
        Create a new table_figure.

        Args:
            payload: Create request DTO

        Returns:
            Created table_figure response DTO
        """
        pass

    def update_table_figure(
        self, table_figure_id: str, payload: ApplicationTableFigureUpdateRequestDto
    ) -> ApplicationTableFigureResponseDto:
        """
        Update an existing table_figure.

        Args:
            table_figure_id: ID of the table_figure to update
            payload: Update request DTO

        Returns:
            Updated table_figure response DTO

        Raises:
            ValueError: If table_figure not found
        """
        pass

    def delete_table_figure(self, table_figure_id: str) -> None:
        """
        Delete a table_figure by ID.

        Args:
            table_figure_id: ID of the table_figure to delete

        Raises:
            ValueError: If table_figure not found
        """
        pass


"""TableFigure service implementation in the application layer."""


class ApplicationTableFigureServiceImpl(ApplicationTableFigureServiceInterface):
    """Implementation of the table_figure service in the application layer."""

    def __init__(
        self,
        table_figure_service: TableFigureServiceInterface = None,
        db_session: Session = None,
    ):
        if table_figure_service:
            self._table_figure_service = table_figure_service
        elif db_session:
            # Create the service chain with injected session
            table_figure_repository = TableFigureRepositoryImpl(db_session=db_session)
            self._table_figure_service = DomainTableFigureServiceImpl(table_figure_repository)
            self._db_session = db_session
            self._owns_session = False
        else:
            # Require db_session to prevent connection leaks
            raise ValueError("db_session is required")

        logger.debug("TableFigureServiceImpl initialized with provided session")

    def __del__(self):
        """Clean up database session if we own it."""
        if hasattr(self, '_owns_session') and self._owns_session and hasattr(self, '_db_session'):
            try:
                self._db_session.close()
            except Exception:
                pass  # Ignore cleanup errors

    def get_table_figures(
        self, page: int, countPerPage: int,
        search: Optional[str] = None,
        jobId: Optional[str] = None,
        generationId: Optional[str] = None,
        deleted: Optional[bool] = False,
        expand: Optional[bool] = False  # Keep parameter but ignore it
    ) -> ApplicationTableFigurePaginatedResponseDto:
        """
        Get paginated figures with optional filtering.

        Args:
            page: Page number (1-indexed)
            countPerPage: Number of items per page
            search: Optional search by name
            jobId: Optional filter by job ID (not used in new structure)
            generationId: Optional filter by generation ID (not used in new structure)
            deleted: Whether to include deleted items
            expand: Ignored parameter (kept for API compatibility)

        Returns:
            Paginated response DTO with metadata
        """
        # Create filter params if any filters are provided (expand is ignored)
        filter_params = None
        if any([search, deleted, jobId]):
            filter_params = TableFigureMapper.to_domain_filter_model(
                search=search,
                job_id=jobId,
                deleted=deleted
            )

        table_figures, total_count = self._table_figure_service.get_table_figures(
            page=page,
            count_per_page=countPerPage,
            filter_params=filter_params
        )

        return TableFigureMapper.to_application_paginated_response_dto(
            domain_models=table_figures,
            total_count=total_count,
            page=page,
            count_per_page=countPerPage,
        )

    def get_simple_table_figure(self, id: str) -> ApplicationTableFigureResponseDto:
        """
        Get a simple table_figure by ID.

        Args:
            id: ID of the table_figure to retrieve
        """
        table_figure = self._table_figure_service.get_table_figure(id)
        return TableFigureMapper.to_application_response_dto(table_figure)

    def get_table_figure(self, id: str) -> ApplicationTableFigureExpandResponseDto:
        """
        Get table_figure by ID.

        Args:
            id: ID of the table_figure to retrieve

        Returns:
            TableFigure response DTO (using expand DTO for backward compatibility)
        """
        table_figure = self._table_figure_service.get_table_figure(id)
        return TableFigureMapper.to_application_expand_response_dto(table_figure)

    def create_table_figure(
        self, payload: ApplicationTableFigureCreateRequestDto
    ) -> ApplicationTableFigureResponseDto:
        """
        Create a new table_figure.

        Args:
            payload: Create request DTO

        Returns:
            TableFigure response DTO
        """
        # Convert application DTO to domain model
        domain_create_model = TableFigureMapper.to_domain_create_model(payload)

        # Call domain service to create table_figure
        table_figure = self._table_figure_service.create_table_figure(domain_create_model)

        # Convert domain model to application response DTO
        return TableFigureMapper.to_application_response_dto(table_figure)

    def update_table_figure(
        self, id: str, payload: ApplicationTableFigureUpdateRequestDto
    ) -> ApplicationTableFigureResponseDto:
        """
        Update an existing table_figure.

        Args:
            id: ID of the table_figure to update
            payload: Update request DTO

        Returns:
            Updated table_figure response DTO
        """
        # Convert application DTO to domain model
        domain_update_model = TableFigureMapper.to_domain_update_model(id, payload)

        # Call domain service to update table_figure
        table_figure = self._table_figure_service.update_table_figure(domain_update_model)

        # Convert domain model to application response DTO
        return TableFigureMapper.to_application_response_dto(table_figure)

    def delete_table_figure(self, id: str) -> None:
        """
        Delete a table_figure by ID.

        Args:
            id: ID of the table_figure to delete
        """
        self._table_figure_service.delete_table_figure(id)

    def soft_delete_table_figure(self, id: str) -> None:
        """
        Soft delete a table_figure by setting its deleted_at timestamp.

        Args:
            id: ID of the table_figure to soft delete

        Raises:
            ValueError: If table_figure not found or has relationships that prevent deletion
        """
        self._table_figure_service.soft_delete_table_figure(id)

    def export_table_figures_by_job_id(self, job_id: str) -> ApplicationTableFigureExportResponseDto:
        """Export all table_figures for a specific job"""
        # Get table_figures from domain service
        table_figures = self._table_figure_service.export_table_figures_by_job_id(job_id)

        # Convert to application DTOs
        table_figure_dtos = []
        for table_figure in table_figures:
            dto = TableFigureMapper.to_application_response_dto(table_figure)
            table_figure_dtos.append(dto)

        # Create export response
        return ApplicationTableFigureExportResponseDto(
            job_id=job_id,
            total_count=len(table_figure_dtos),
            table_figures=table_figure_dtos,
            exported_at=datetime.now()
        )

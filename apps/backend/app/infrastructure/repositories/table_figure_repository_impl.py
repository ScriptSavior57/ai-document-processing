from datetime import datetime
from typing import List, Optional, Tuple
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.table_figure import TableFigure
from app.domain.interfaces.table_figure_repository_interface import (
    TableFigureRepositoryInterface,
)
from app.domain.models.table_figure_models import (
    DomainTableFigureCreateModel,
    DomainTableFigureFilterModel,
    DomainTableFigureResponseModel,
    DomainTableFigureUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class TableFigureRepositoryImpl(TableFigureRepositoryInterface, BaseMySqlRepository):
    """Implementation of TableFigure repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session (required)
        """
        if db_session is None:
            raise ValueError("db_session is required")
        BaseMySqlRepository.__init__(self, db_session)

    def __del__(self):
        """Clean up database session if we own it."""
        # Note: Session cleanup is handled by the caller/dependency injection system
        pass

    def _to_domain_model(self, table_figure: TableFigure) -> DomainTableFigureResponseModel:
        """
        Convert DB model to domain model.

        Args:
            table_figure: TableFigure DB model

        Returns:
            Domain model representation of table_figure
        """
        return DomainTableFigureResponseModel(
            id=table_figure.id,
            name=table_figure.name,
            extracted_type=table_figure.extracted_type,
            uploaded_drawing_type=table_figure.uploaded_drawing_type,
            columns=table_figure.columns,
            column_with_code=table_figure.column_with_code,
            records=table_figure.records,
            job_id=table_figure.job_id,
            generation_id=table_figure.generation_id,
            created_at=table_figure.created_at,
            updated_at=table_figure.updated_at,
            deleted_at=table_figure.deleted_at,
        )

    def get_by_id(self, table_figure_id: str) -> Optional[DomainTableFigureResponseModel]:
        """
        Get table_figure by ID.

        Args:
            table_figure_id: ID of the table_figure to retrieve

        Returns:
            Domain model or None if not found
        """
        try:
            result = self.session.execute(
                select(TableFigure)
                .where(TableFigure.id == table_figure_id, TableFigure.deleted_at.is_(None))
            ).scalar_one_or_none()

            if result is None:
                return None

            return self._to_domain_model(result)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching table_figure by ID: {e}", exc_info=True)
            raise

    def get_all(self) -> List[DomainTableFigureResponseModel]:
        """
        Get all table_figures that are not soft-deleted.

        Returns:
            List of domain models
        """
        table_figures = self.session.execute(
            select(TableFigure).where(TableFigure.deleted_at.is_(None))
        ).scalars().all()

        return [self._to_domain_model(table_figure) for table_figure in table_figures]

    def get_paginated(
        self, page: int, count_per_page: int, filter_params: Optional[DomainTableFigureFilterModel] = None
    ) -> Tuple[List[DomainTableFigureResponseModel], int]:
        """
        Get table_figures with pagination and optional filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters

        Returns:
            Tuple of (table_figures as domain models, total count)
        """
        # Base query
        base_query = select(TableFigure)

        # Handle deleted filter (default is to exclude deleted items)
        if filter_params and filter_params.deleted:
            # Include both deleted and non-deleted items
            pass
        else:
            # Only include non-deleted items (default behavior)
            base_query = base_query.where(TableFigure.deleted_at.is_(None))

        # Apply filters if provided
        if filter_params:
            if filter_params.search:
                # Search by name using case-insensitive search
                base_query = base_query.where(TableFigure.name.ilike(f"%{filter_params.search}%"))
            if filter_params.job_id:
                base_query = base_query.where(TableFigure.job_id == filter_params.job_id)

        # Count total matching rows (for pagination metadata)
        count_query = select(func.count()).select_from(base_query.subquery())
        total = self.session.execute(count_query).scalar_one()

        # Apply pagination
        offset = (page - 1) * count_per_page

        # Final query with pagination
        table_figures = self.session.execute(
            base_query.offset(offset).limit(count_per_page)
        ).scalars().all()

        return [self._to_domain_model(table_figure) for table_figure in table_figures], total

    def create(self, table_figure_data: DomainTableFigureCreateModel) -> DomainTableFigureResponseModel:
        """
        Create a new table_figure.

        Args:
            table_figure_data: Domain model with table_figure creation data

        Returns:
            Created table_figure as domain model
        """
        new_table_figure = TableFigure(
            id=str(uuid4()),
            name=table_figure_data.name,
            column_with_code=table_figure_data.column_with_code,
            job_id=table_figure_data.job_id,
            generation_id=table_figure_data.generation_id,
            columns=table_figure_data.columns,
            records=table_figure_data.records,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

        self.session.add(new_table_figure)
        self.session.commit()
        self.session.refresh(new_table_figure)

        return self._to_domain_model(new_table_figure)

    def update(self, table_figure_data: DomainTableFigureUpdateModel) -> DomainTableFigureResponseModel:
        """
        Update an existing table_figure.

        Args:
            table_figure_data: Domain model with table_figure update data

        Returns:
            Updated table_figure as domain model

        Raises:
            ValueError: If table_figure not found
        """
        table_figure = self.session.execute(
            select(TableFigure).where(TableFigure.id == table_figure_data.id)
        ).scalar_one_or_none()

        if table_figure is None:
            raise ValueError(f"TableFigure with ID {table_figure_data.id} not found")

        # Only update fields that are provided
        if table_figure_data.name is not None:
            table_figure.name = table_figure_data.name
        if table_figure_data.extracted_type is not None:
            table_figure.extracted_type = table_figure_data.extracted_type
        if table_figure_data.uploaded_drawing_type is not None:
            table_figure.uploaded_drawing_type = table_figure_data.uploaded_drawing_type
        if table_figure_data.columns is not None:
            table_figure.columns = table_figure_data.columns
        if table_figure_data.column_with_code is not None:
            table_figure.column_with_code = table_figure_data.column_with_code
        if table_figure_data.records is not None:
            table_figure.records = table_figure_data.records
        if table_figure_data.job_id is not None:
            table_figure.job_id = table_figure_data.job_id
        if table_figure_data.generation_id is not None:
            table_figure.generation_id = table_figure_data.generation_id

        table_figure.updated_at = datetime.now()

        self.session.commit()
        self.session.refresh(table_figure)

        return self._to_domain_model(table_figure)

    def delete(self, table_figure_id: str) -> None:
        """
        Soft delete a table_figure by ID.

        Args:
            table_figure_id: ID of the table_figure to delete

        Raises:
            ValueError: If table_figure not found
        """
        table_figure = self.session.execute(
            select(TableFigure).where(TableFigure.id == table_figure_id)
        ).scalar_one_or_none()

        if table_figure is None:
            raise ValueError(f"TableFigure with ID {table_figure_id} not found")

        # Soft delete
        table_figure.deleted_at = datetime.now()
        self.session.commit()

    def soft_delete(self, table_figure_id: str) -> None:
        """
        Soft delete a table_figure by setting its deleted_at timestamp.

        This method is functionally identical to delete() since it already
        performs a soft delete by setting the deleted_at timestamp.

        Args:
            table_figure_id: ID of the table_figure to soft delete

        Raises:
            ValueError: If table_figure not found
        """
        return self.delete(table_figure_id)

    def hard_delete(self, table_figure_id: str) -> None:
        """
        Hard delete a table_figure by ID.

        Args:
            table_figure_id: ID of the table_figure to permanently delete

        Raises:
            ValueError: If table_figure not found
        """
        table_figure = self.session.execute(
            select(TableFigure).where(TableFigure.id == table_figure_id)
        ).scalar_one_or_none()

        if table_figure is None:
            raise ValueError(f"TableFigure with ID {table_figure_id} not found")

        self.session.delete(table_figure)
        self.session.commit()

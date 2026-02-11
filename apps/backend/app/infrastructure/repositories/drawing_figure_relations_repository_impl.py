from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.db.models.drawing_figure import DrawingFigure
from app.db.models.table_figure import TableFigure
from app.domain.interfaces.drawing_figure_repository_interface import (
    DrawingFigureRepositoryInterface,
)
from app.domain.models.drawing_figure_relations_models import (
    DomainDrawingFigureRelationsCreateModel,
    DomainDrawingFigureRelationsFilterModel,
    DomainDrawingFigureRelationsResponseModel,
    DomainDrawingFigureRelationsUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class DrawingFigureRelationsRepositoryImpl(DrawingFigureRepositoryInterface, BaseMySqlRepository):
    """Implementation of Drawing figure Relation repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session (required)
        """
        if db_session is None:
            raise ValueError("db_session is required")
        BaseMySqlRepository.__init__(self, db_session)

    def get_by_id(self, drawing_figure_relation_id: str) -> Optional[DomainDrawingFigureRelationsResponseModel]:
        """
        Get drawing figure relation by ID.

        Args:
            drawing_figure_relation_id: ID of the drawing figure relation to retrieve

        Returns:
            Domain model with relationships or None if not found
        """
        relation = (
            self.session.query(DrawingFigure)
            .filter(DrawingFigure.id == drawing_figure_relation_id)
            .first()
        )

        if relation is None:
            return None

        return DomainDrawingFigureRelationsResponseModel(
            id=relation.id,
            tableFigureId=relation.table_figure_id,
            drawingId=relation.drawing_id,
            backgroundImageSize=relation.background_image_size,
            backgroundImagePath=relation.background_image_path,
            points_pt=relation.points_pt,  # Field name matches database model
        )

    def get_paginated(
        self, page: int, count_per_page: int, filter_params: Optional[DomainDrawingFigureRelationsFilterModel] = None, fetchAll: bool = False
    ) -> Tuple[List[DomainDrawingFigureRelationsResponseModel], int, int]:
        """
        Get drawing figure relations with pagination and optional filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (drawing figure relations as domain models, total count, total pages)
        """
        # Build query
        query = self.session.query(DrawingFigure)

        # Apply filters
        if filter_params:
            if filter_params.drawingId:
                query = query.filter(DrawingFigure.drawing_id == filter_params.drawingId)
            if filter_params.tableFigureId:
                query = query.filter(DrawingFigure.table_figure_id == filter_params.tableFigureId)
            if filter_params.tableFigureName:
                query = query.join(TableFigure, DrawingFigure.table_figure_id == TableFigure.id).filter(TableFigure.name.like(f"%{filter_params.tableFigureName}%"))

        # Get total count
        total_count = query.count()

        # Apply pagination
        if not fetchAll:
            query = query.order_by(DrawingFigure.id).offset((page - 1) * count_per_page).limit(count_per_page)

        relations = query.all()

        # Convert to domain models
        domain_relations = []
        for relation in relations:
            domain_relations.append(
                DomainDrawingFigureRelationsResponseModel(
                    id=relation.id,
                    tableFigureId=relation.table_figure_id,
                    drawingId=relation.drawing_id,
                    backgroundImageSize=relation.background_image_size,
                    backgroundImagePath=relation.background_image_path,
                    points_pt=relation.points_pt,  # Field name matches database model
                )
            )

        # Calculate total pages
        total_pages = (total_count + count_per_page - 1) // count_per_page if total_count > 0 else 0

        return domain_relations, total_count, total_pages

    def create(self, drawing_figure_relations_data: DomainDrawingFigureRelationsCreateModel) -> Optional[DomainDrawingFigureRelationsResponseModel]:
        """
        Create a new drawing figure relation.

        Args:
            drawing_figure_relations_data: Domain model with drawing figure relation creation data

        Returns:
            Created drawing figure relation as domain model
        """
        # Check if relation already exists
        existing_relation = (
            self.session.query(DrawingFigure)
            .filter(
                DrawingFigure.drawing_id == drawing_figure_relations_data.drawingId,
                DrawingFigure.table_figure_id == drawing_figure_relations_data.tableFigureId
            )
            .first()
        )

        if existing_relation:
            raise ValueError("Drawing figure Relation is already existed")
        # Create relation
        new_relation = DrawingFigure(
            drawing_id=drawing_figure_relations_data.drawingId,
            table_figure_id=drawing_figure_relations_data.tableFigureId,
            background_image_size=drawing_figure_relations_data.backgroundImageSize,
            background_image_path=drawing_figure_relations_data.backgroundImagePath,
            points_pt=drawing_figure_relations_data.points_pt,
        )

        # Save to database
        self.session.add(new_relation)
        self.session.flush()
        self.session.refresh(new_relation)  # Refresh to get actual DB values

        drawing_figure_response = DomainDrawingFigureRelationsResponseModel(
            id=new_relation.id,
            drawingId=new_relation.drawing_id,
            tableFigureId=new_relation.table_figure_id,
            backgroundImageSize=new_relation.background_image_size,
            backgroundImagePath=new_relation.background_image_path,
            points_pt=new_relation.points_pt,
        )

        # Commit transaction
        self.session.commit()

        return drawing_figure_response

    def update(self, drawing_figure_relation_data: DomainDrawingFigureRelationsUpdateModel) -> DomainDrawingFigureRelationsResponseModel:
        """
        Update an existing drawing figure relation.

        Args:
            drawing_figure_relation_data: Domain model with drawing figure relation update data

        Returns:
            Updated drawing figure relation as domain model

        Raises:
            ValueError: If drawing figure relation not found
        """
        # Get relation
        drawing_figure_relation_to_update = (
            self.session.query(DrawingFigure)
            .filter(DrawingFigure.id == drawing_figure_relation_data.id)
            .first()
        )

        if drawing_figure_relation_to_update is None:
            raise ValueError("Drawing Figure Relation not found")

        # Update drawing figure relation fields
        if drawing_figure_relation_data.drawingId is not None:
            drawing_figure_relation_to_update.drawing_id = drawing_figure_relation_data.drawingId

        if drawing_figure_relation_data.tableFigureId is not None:
            drawing_figure_relation_to_update.table_figure_id = drawing_figure_relation_data.tableFigureId

        # Update new fields
        if drawing_figure_relation_data.backgroundImageSize is not None:
            # Convert BackgroundImageSize domain object to dict for JSON storage
            if hasattr(drawing_figure_relation_data.backgroundImageSize, 'dict'):
                drawing_figure_relation_to_update.background_image_size = drawing_figure_relation_data.backgroundImageSize.dict()
            else:
                drawing_figure_relation_to_update.background_image_size = drawing_figure_relation_data.backgroundImageSize

        if drawing_figure_relation_data.backgroundImagePath is not None:
            drawing_figure_relation_to_update.background_image_path = drawing_figure_relation_data.backgroundImagePath

        if drawing_figure_relation_data.points_pt is not None:
            # Direct assignment - points_pt is already a list
            drawing_figure_relation_to_update.points_pt = drawing_figure_relation_data.points_pt

        # Save to database
        self.session.flush()

        drawing_figure_relation_model = DomainDrawingFigureRelationsResponseModel(
            id=drawing_figure_relation_to_update.id,
            drawingId=drawing_figure_relation_to_update.drawing_id,
            tableFigureId=drawing_figure_relation_to_update.table_figure_id,
            backgroundImageSize=drawing_figure_relation_to_update.background_image_size,
            backgroundImagePath=drawing_figure_relation_to_update.background_image_path,
            points_pt=drawing_figure_relation_to_update.points_pt,
        )

        # Commit changes to database
        self.session.commit()

        return drawing_figure_relation_model

    def delete(self, drawing_figure_relation: str) -> None:
        """
        Delete a drawing figure relation by ID (hard delete since no soft delete support).

        Args:
            drawing_figure_relation: ID of the drawing figure relation to delete

        Raises:
            ValueError: If drawing figure relation not found
        """
        # Get relation
        relation = (
            self.session.query(DrawingFigure)
            .filter(DrawingFigure.id == drawing_figure_relation)
            .first()
        )

        if relation is None:
            raise ValueError("Drawing Figure Relation not found")

        # Hard delete since no soft delete columns
        self.session.delete(relation)

        # Commit transaction
        self.session.commit()

from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.db.models.drawing_floor import DrawingFloor
from app.domain.interfaces.drawing_floor_repository_interface import (
    DrawingFloorRepositoryInterface,
)
from app.domain.models.drawing_floor_models import (
    DomainDrawingFloorCreateModel,
    DomainDrawingFloorFilterModel,
    DomainDrawingFloorResponseModel,
    DomainDrawingFloorUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class DrawingFloorRepositoryImpl(DrawingFloorRepositoryInterface, BaseMySqlRepository):
    """Implementation of Drawing Floor Relation repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session (required)
        """
        if db_session is None:
            raise ValueError("db_session is required")
        BaseMySqlRepository.__init__(self, db_session)

    def get_by_id(self, drawing_floor_relation_id: str) -> Optional[DomainDrawingFloorResponseModel]:
        """
        Get drawing floor relation by ID.

        Args:
            drawing_floor_relation_id: ID of the drawing floor relation to retrieve

        Returns:
            Domain model or None if not found
        """
        relation = self.session.query(DrawingFloor).filter(DrawingFloor.id == drawing_floor_relation_id).first()

        if relation is None:
            return None

        return DomainDrawingFloorResponseModel(
            id=relation.id,
            drawing_id=relation.drawing_id,
            floor_id=relation.floor_id,
            background_image_size=relation.background_image_size,
            background_image_path=relation.background_image_path,
            points_pt=relation.points_pt,  # Field name matches database model
            bbox_relative=None,  # Deprecated - using points_pt instead
            created_at=datetime.now(),  # TODO: Use actual timestamps from DB
            updated_at=datetime.now(),
            deleted_at=None,
        )

    def get_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingFloorFilterModel] = None,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainDrawingFloorResponseModel], int, int]:
        """
        Get drawing floor relations with pagination and optional filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (drawing floor relations as domain models, total count, total pages)
        """
        # Build query
        query = self.session.query(DrawingFloor)

        # Apply filters
        if filter_params:
            if filter_params.drawing_id:
                query = query.filter(DrawingFloor.drawing_id == filter_params.drawing_id)
            if filter_params.floor_id:
                query = query.filter(DrawingFloor.floor_id == filter_params.floor_id)

        # Get total count
        total_count = query.count()

        # Apply pagination
        if not fetchAll:
            query = query.order_by(DrawingFloor.id).offset((page - 1) * count_per_page).limit(count_per_page)

        relations = query.all()

        # Calculate total pages
        total_pages = (total_count + count_per_page - 1) // count_per_page if total_count > 0 else 0

        # Convert to domain models
        domain_relations = []
        for relation in relations:
            domain_relations.append(
                DomainDrawingFloorResponseModel(
                    id=relation.id,
                    drawing_id=relation.drawing_id,
                    floor_id=relation.floor_id,
                    background_image_size=relation.background_image_size,
                    background_image_path=relation.background_image_path,
                    points_pt=relation.points_pt,  # Field name matches database model
                    bbox_relative=None,  # Deprecated - using points_pt instead
                    created_at=datetime.now(),  # TODO: Use actual timestamps from DB
                    updated_at=datetime.now(),
                    deleted_at=None,
                )
            )

        return domain_relations, total_count, total_pages

    # Removed get_with_relations method as expand functionality is no longer used

    def create(self, drawing_floor_relation_data: DomainDrawingFloorCreateModel) -> DomainDrawingFloorResponseModel:
        """
        Create a new drawing floor relation.

        Args:
            drawing_floor_relation_data: Domain model with drawing floor relation creation data

        Returns:
            Created drawing floor relation as domain model
        """
        # Create relation
        new_relation = DrawingFloor(
            drawing_id=drawing_floor_relation_data.drawing_id,
            floor_id=drawing_floor_relation_data.floor_id,
            background_image_size=drawing_floor_relation_data.background_image_size,
            background_image_path=drawing_floor_relation_data.background_image_path,
            points_pt=drawing_floor_relation_data.points_pt,
            # bbox_relative is deprecated - using points_pt instead
        )

        # Save to database
        self.session.add(new_relation)
        self.session.flush()

        drawing_floor_response = DomainDrawingFloorResponseModel(
            id=new_relation.id,
            drawing_id=new_relation.drawing_id,
            floor_id=new_relation.floor_id,
            background_image_size=new_relation.background_image_size,
            background_image_path=new_relation.background_image_path,
            points_pt=new_relation.points_pt,
            bbox_relative=None,  # Deprecated - using points_pt instead
            created_at=datetime.now(),  # TODO: Use actual timestamps from DB
            updated_at=datetime.now(),
            deleted_at=None,
        )

        # Commit transaction
        self.session.commit()

        return drawing_floor_response

    def update(self, drawing_floor_relation_data: DomainDrawingFloorUpdateModel) -> DomainDrawingFloorResponseModel:
        """
        Update an existing drawing floor relation.

        Args:
            drawing_floor_relation_data: Domain model with drawing floor relation update data

        Returns:
            Updated drawing floor relation as domain model

        Raises:
            ValueError: If drawing floor relation not found
        """
        # Get relation
        drawing_floor_relation_to_update = self.session.query(DrawingFloor).filter(DrawingFloor.id == drawing_floor_relation_data.id).first()

        if drawing_floor_relation_to_update is None:
            raise ValueError("Drawing Floor Relation not found or already deleted")

        # Update drawing floor relation fields
        if drawing_floor_relation_data.drawing_id is not None:
            drawing_floor_relation_to_update.drawing_id = drawing_floor_relation_data.drawing_id

        if drawing_floor_relation_data.floor_id is not None:
            drawing_floor_relation_to_update.floor_id = drawing_floor_relation_data.floor_id

        if drawing_floor_relation_data.background_image_size is not None:
            # Convert BackgroundImageSize domain object to dict for JSON storage
            if hasattr(drawing_floor_relation_data.background_image_size, 'dict'):
                drawing_floor_relation_to_update.background_image_size = drawing_floor_relation_data.background_image_size.dict()
            else:
                drawing_floor_relation_to_update.background_image_size = drawing_floor_relation_data.background_image_size

        if drawing_floor_relation_data.background_image_path is not None:
            drawing_floor_relation_to_update.background_image_path = drawing_floor_relation_data.background_image_path

        if drawing_floor_relation_data.points_pt is not None:
            # Direct assignment - points_pt is already a list
            drawing_floor_relation_to_update.points_pt = drawing_floor_relation_data.points_pt

        # bbox_relative is deprecated - using points_pt instead
        # Ignore bbox_relative if provided in update data

        # Save to database
        self.session.flush()

        drawing_floor_relation_model = DomainDrawingFloorResponseModel(
            id=drawing_floor_relation_to_update.id,
            drawing_id=drawing_floor_relation_to_update.drawing_id,
            floor_id=drawing_floor_relation_to_update.floor_id,
            background_image_size=drawing_floor_relation_to_update.background_image_size,
            background_image_path=drawing_floor_relation_to_update.background_image_path,
            points_pt=drawing_floor_relation_to_update.points_pt,
            bbox_relative=None,  # Deprecated - using points_pt instead
            created_at=datetime.now(),  # TODO: Use actual timestamps from DB
            updated_at=datetime.now(),
            deleted_at=None,
        )

        # Commit changes to database
        self.session.commit()
        return drawing_floor_relation_model

    def delete(self, drawing_floor_relation_id: str) -> None:
        """
        Delete a drawing floor relation by ID.

        Args:
            drawing_floor_relation_id: ID of the drawing floor relation to delete

        Raises:
            ValueError: If drawing floor relation not found
        """
        # Get relation
        relation = self.session.query(DrawingFloor).filter(DrawingFloor.id == drawing_floor_relation_id).first()

        if relation is None:
            raise ValueError("Drawing Floor Relation not found")

        # Delete relation (hard delete)
        self.session.delete(relation)
        # Commit transaction
        self.session.commit()

    def exists_by_drawing_and_floor(self, drawing_id: str, floor_id: str, exclude_id: Optional[str] = None) -> bool:
        """
        Check if a relation between drawing and floor already exists.

        Args:
            drawing_id: ID of the drawing
            floor_id: ID of the floor
            exclude_id: Optional ID to exclude from the check (for updates)

        Returns:
            True if relation exists, False otherwise
        """
        query = self.session.query(DrawingFloor).filter(
            DrawingFloor.drawing_id == drawing_id,
            DrawingFloor.floor_id == floor_id
        )

        if exclude_id:
            query = query.filter(DrawingFloor.id != exclude_id)

        return query.first() is not None

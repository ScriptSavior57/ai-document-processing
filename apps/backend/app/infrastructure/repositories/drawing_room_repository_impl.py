from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.db.models.drawing_room import DrawingRoom
from app.db.models.room import Room
from app.domain.interfaces.drawing_room_repository_interface import (
    DrawingRoomRepositoryInterface,
)
from app.domain.models.drawing_room_models import (
    DomainDrawingRoomCreateModel,
    DomainDrawingRoomFilterModel,
    DomainDrawingRoomResponseModel,
    DomainDrawingRoomUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class DrawingRoomRepositoryImpl(DrawingRoomRepositoryInterface, BaseMySqlRepository):
    """Implementation of Drawing Room Relation repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session (required)
        """
        if db_session is None:
            raise ValueError("db_session is required")
        BaseMySqlRepository.__init__(self, db_session)

    def get_by_id(self, drawing_room_relation_id: str) -> Optional[DomainDrawingRoomResponseModel]:
        """
        Get drawing room relation by ID.

        Args:
            drawing_room_relation_id: ID of the drawing room relation to retrieve

        Returns:
            Domain model or None if not found
        """
        relation = self.session.query(DrawingRoom).filter(DrawingRoom.id == drawing_room_relation_id).first()

        if relation is None:
            return None

        return DomainDrawingRoomResponseModel(
            id=relation.id,
            drawing_id=relation.drawing_id,
            room_id=relation.room_id,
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
        filter_params: Optional[DomainDrawingRoomFilterModel] = None,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainDrawingRoomResponseModel], int, int]:
        """
        Get drawing room relations with pagination and optional filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (drawing room relations as domain models, total count, total pages)
        """
        # Build query
        query = self.session.query(DrawingRoom)

        # Apply filters
        if filter_params:
            if filter_params.drawing_id:
                query = query.filter(DrawingRoom.drawing_id == filter_params.drawing_id)
            if filter_params.room_id:
                query = query.filter(DrawingRoom.room_id == filter_params.room_id)
            if filter_params.room_name:
                query = query.join(Room, DrawingRoom.room_id == Room.id).filter(Room.name.like(f"%{filter_params.room_name}%"))

        # Get total count
        total_count = query.count()

        # Sort by id descending (newest first, since id is auto-incrementing)
        query = query.order_by(DrawingRoom.id.desc())

        # Apply pagination
        if not fetchAll:
            query = query.offset((page - 1) * count_per_page).limit(count_per_page)

        relations = query.all()

        # Calculate total pages
        total_pages = (total_count + count_per_page - 1) // count_per_page if total_count > 0 else 0

        # Convert to domain models
        domain_relations = []
        for relation in relations:
            domain_relations.append(
                DomainDrawingRoomResponseModel(
                    id=relation.id,
                    drawing_id=relation.drawing_id,
                    room_id=relation.room_id,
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

    def get_with_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingRoomFilterModel] = None,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainDrawingRoomResponseModel], int, int]:
        """
        Get drawing room relations with expanded related data.
        For now, this is the same as get_paginated until relationships are properly set up.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (drawing room relations, total count, total pages)
        """
        # For now, just call get_paginated since relationships aren't fully set up
        return self.get_paginated(page, count_per_page, filter_params, fetchAll)

    def create(self, drawing_room_relation_data: DomainDrawingRoomCreateModel) -> DomainDrawingRoomResponseModel:
        """
        Create a new drawing room relation.

        Args:
            drawing_room_relation_data: Domain model with drawing room relation creation data

        Returns:
            Created drawing room relation as domain model
        """
        # Create relation
        new_relation = DrawingRoom(
            drawing_id=drawing_room_relation_data.drawing_id,
            room_id=drawing_room_relation_data.room_id,
            background_image_size=(
                drawing_room_relation_data.background_image_size.dict()
                if drawing_room_relation_data.background_image_size and hasattr(drawing_room_relation_data.background_image_size, 'dict')
                else drawing_room_relation_data.background_image_size
            ),
            background_image_path=drawing_room_relation_data.background_image_path,
            points_pt=drawing_room_relation_data.points_pt,
            # bbox_relative is deprecated - using points_pt instead
        )

        # Save to database
        self.session.add(new_relation)
        self.session.flush()

        drawing_room_response = DomainDrawingRoomResponseModel(
            id=new_relation.id,
            drawing_id=new_relation.drawing_id,
            room_id=new_relation.room_id,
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

        return drawing_room_response

    def update(self, drawing_room_relation_data: DomainDrawingRoomUpdateModel) -> DomainDrawingRoomResponseModel:
        """
        Update an existing drawing room relation.

        Args:
            drawing_room_relation_data: Domain model with drawing room relation update data

        Returns:
            Updated drawing room relation as domain model

        Raises:
            ValueError: If drawing room relation not found
        """
        # Get relation
        drawing_room_relation_to_update = self.session.query(DrawingRoom).filter(DrawingRoom.id == drawing_room_relation_data.id).first()

        if drawing_room_relation_to_update is None:
            raise ValueError("Drawing Room Relation not found or already deleted")

        # Update drawing room relation fields
        if drawing_room_relation_data.drawing_id is not None:
            drawing_room_relation_to_update.drawing_id = drawing_room_relation_data.drawing_id

        if drawing_room_relation_data.room_id is not None:
            drawing_room_relation_to_update.room_id = drawing_room_relation_data.room_id

        if drawing_room_relation_data.background_image_size is not None:
            # Convert BackgroundImageSize domain object to dict for JSON storage
            if hasattr(drawing_room_relation_data.background_image_size, 'dict'):
                drawing_room_relation_to_update.background_image_size = drawing_room_relation_data.background_image_size.dict()
            else:
                drawing_room_relation_to_update.background_image_size = drawing_room_relation_data.background_image_size

        if drawing_room_relation_data.background_image_path is not None:
            drawing_room_relation_to_update.background_image_path = drawing_room_relation_data.background_image_path

        if drawing_room_relation_data.points_pt is not None:
            # Direct assignment - points_pt is already a list
            drawing_room_relation_to_update.points_pt = drawing_room_relation_data.points_pt

        # bbox_relative is deprecated - using points_pt instead
        # Ignore bbox_relative if provided in update data

        # Save to database
        self.session.flush()

        drawing_room_relation_model = DomainDrawingRoomResponseModel(
            id=drawing_room_relation_to_update.id,
            drawing_id=drawing_room_relation_to_update.drawing_id,
            room_id=drawing_room_relation_to_update.room_id,
            background_image_size=drawing_room_relation_to_update.background_image_size,
            background_image_path=drawing_room_relation_to_update.background_image_path,
            points_pt=drawing_room_relation_to_update.points_pt,
            bbox_relative=None,  # Deprecated - using points_pt instead
            created_at=datetime.now(),  # TODO: Use actual timestamps from DB
            updated_at=datetime.now(),
            deleted_at=None,
        )

        # Commit changes to database
        self.session.commit()
        return drawing_room_relation_model

    def delete(self, drawing_room_relation_id: str) -> None:
        """
        Delete a drawing room relation by ID.

        Args:
            drawing_room_relation_id: ID of the drawing room relation to delete

        Raises:
            ValueError: If drawing room relation not found
        """
        # Get relation
        relation = self.session.query(DrawingRoom).filter(DrawingRoom.id == drawing_room_relation_id).first()

        if relation is None:
            raise ValueError("Drawing Room Relation not found")

        # Delete relation
        self.session.delete(relation)
        self.session.commit()

    def exists_by_drawing_and_room(self, drawing_id: str, room_id: str, exclude_id: Optional[str] = None) -> bool:
        """
        Check if a relation between drawing and room already exists.

        Args:
            drawing_id: Drawing ID
            room_id: Room ID
            exclude_id: Optional ID to exclude from the check (for updates)

        Returns:
            True if relation exists, False otherwise
        """
        query = self.session.query(DrawingRoom).filter(
            DrawingRoom.drawing_id == drawing_id,
            DrawingRoom.room_id == room_id
        )

        if exclude_id:
            query = query.filter(DrawingRoom.id != exclude_id)

        return query.first() is not None

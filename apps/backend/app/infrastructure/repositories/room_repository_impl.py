from datetime import datetime
from typing import List, Optional, Tuple
from uuid import uuid4

from sqlalchemy.orm import Session

from app.db.models.room import Room
from app.domain.models.room_models import (
    DomainRoomCreateModel,
    DomainRoomFilterModel,
    DomainRoomResponseModel,
    DomainRoomUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class RoomRepositoryImpl(BaseMySqlRepository):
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

    def get_rooms(self) -> List[DomainRoomResponseModel]:
        rows = self.session.query(Room).filter(Room.deleted_at.is_(None)).all()

        if rows is None:
            raise ValueError("Rooms not found.")

        rooms = [
            DomainRoomResponseModel(
                id=row.id,
                name=row.name,
                uploaded_drawing_type=row.uploaded_drawing_type,
                floor_id=row.floor_id,
                file_id=row.file_id,
                job_id=row.job_id,
                generation_id=row.generation_id,
                created_at=row.created_at,
                updated_at=row.updated_at,
                deleted_at=row.deleted_at,
            )
            for row in rows
        ]
        return rooms

    def get_rooms_paginated(
        self, page: int, count_per_page: int,
        filter_params: Optional[DomainRoomFilterModel] = None
    ) -> Tuple[List[DomainRoomResponseModel], int]:
        """
        Get paginated rooms with optional filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters

        Returns:
            Tuple of (list of domain models, total count)
        """
        # Start with base query
        query = self.session.query(Room)

        # Handle deleted filter (default is to exclude deleted items)
        if filter_params and filter_params.deleted:
            # Include both deleted and non-deleted items
            pass
        else:
            # Only include non-deleted items (default behavior)
            query = query.filter(Room.deleted_at.is_(None))

        # Apply filters if provided
        if filter_params:
            if filter_params.search:
                # Search by name using case-insensitive search
                query = query.filter(Room.name.ilike(f"%{filter_params.search}%"))

            if filter_params.job_id:
                query = query.filter(Room.job_id == filter_params.job_id)

            if filter_params.floor_id:
                query = query.filter(Room.floor_id == filter_params.floor_id)

        # Get total count before pagination
        total_count = query.count()

        # Sort by created_at descending (newest first)
        query = query.order_by(Room.created_at.desc())

        # Apply pagination
        offset = (page - 1) * count_per_page
        rows = query.offset(offset).limit(count_per_page).all()

        if rows is None:
            raise ValueError("Rooms not found.")

        rooms = [
            DomainRoomResponseModel(
                id=row.id,
                name=row.name,
                uploaded_drawing_type=row.uploaded_drawing_type,
                floor_id=row.floor_id,
                file_id=row.file_id,
                job_id=row.job_id,
                generation_id=row.generation_id,
                created_at=row.created_at,
                updated_at=row.updated_at,
                deleted_at=row.deleted_at,
            )
            for row in rows
        ]
        return rooms, total_count

    def get_room(self, room_id: str) -> Optional[DomainRoomResponseModel]:
        row = self.session.query(Room).filter(Room.id == room_id, Room.deleted_at.is_(None)).first()

        if row is None:
            raise ValueError("Room not found.")

        return DomainRoomResponseModel(
            id=row.id,
            name=row.name,
            uploaded_drawing_type=row.uploaded_drawing_type,
            floor_id=row.floor_id,
            file_id=row.file_id,
            job_id=row.job_id,
            generation_id=row.generation_id,
            created_at=row.created_at,
            updated_at=row.updated_at,
            deleted_at=row.deleted_at,
        )

    def create_room(
        self, payload: DomainRoomCreateModel
    ) -> DomainRoomResponseModel:
        new_room = Room(
            id=str(uuid4()),
            name=payload.name,
            uploaded_drawing_type=payload.uploaded_drawing_type,
            file_id=payload.file_id,
            job_id=payload.job_id,
            generation_id=payload.generation_id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        self.session.add(new_room)
        self.session.commit()
        self.session.refresh(new_room)

        return DomainRoomResponseModel(
            id=new_room.id,
            name=new_room.name,
            uploaded_drawing_type=new_room.uploaded_drawing_type,
            file_id=new_room.file_id,
            job_id=new_room.job_id,
            generation_id=new_room.generation_id,
            created_at=new_room.created_at,
            updated_at=new_room.updated_at,
            deleted_at=new_room.deleted_at,
        )

    def update_room(
        self, room_id: str, payload: DomainRoomUpdateModel
    ) -> DomainRoomResponseModel:
        room = self.session.query(Room).filter(Room.id == room_id, Room.deleted_at.is_(None)).first()
        if not room:
            raise ValueError("Room not found")

        room.name = payload.name or room.name
        room.uploaded_drawing_type = payload.uploaded_drawing_type if payload.uploaded_drawing_type is not None else room.uploaded_drawing_type
        room.file_id = payload.file_id or room.file_id
        room.job_id = payload.job_id or room.job_id
        room.generation_id = payload.generation_id or room.generation_id
        room.updated_at = datetime.now()

        self.session.commit()
        self.session.refresh(room)

        return DomainRoomResponseModel(
            id=room.id,
            name=room.name,
            uploaded_drawing_type=room.uploaded_drawing_type,
            file_id=room.file_id,
            job_id=room.job_id,
            generation_id=room.generation_id,
            created_at=room.created_at,
            updated_at=room.updated_at,
            deleted_at=room.deleted_at,
        )

    def delete_room(self, room_id: str) -> None:
        """
        Permanently delete a room from the database
        only if it has already been soft-deleted.

        Args:
            room_id: The ID of the room to delete

        Raises:
            ValueError: If room is not soft-deleted or not found
        """
        room = self.session.query(Room).filter(Room.id == room_id, Room.deleted_at.isnot(None)).first()
        if room is None:
            raise ValueError("Room not found or not soft-deleted.")

        self.session.delete(room)
        self.session.commit()

    def soft_delete_room(self, room_id: str) -> None:
        """
        Soft delete a room by setting its deleted_at timestamp.

        Args:
            room_id: The ID of the room to soft delete

        Raises:
            ValueError: If room not found
        """
        room = self.session.query(Room).filter(Room.id == room_id, Room.deleted_at.is_(None)).first()
        if room is None:
            raise ValueError(f"Room with ID {room_id} not found.")

        room.deleted_at = datetime.now()
        self.session.commit()

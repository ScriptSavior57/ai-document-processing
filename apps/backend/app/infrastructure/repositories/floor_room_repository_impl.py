from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session, joinedload

from app.db.models.floor import Floor
from app.db.models.floor_room import FloorRoom
from app.db.models.room import Room
from app.domain.interfaces.floor_room_repository_interface import (
    FloorRoomRepositoryInterface,
)
from app.domain.models.floor_room_models import (
    DomainFloorRoomCreateModel,
    DomainFloorRoomExpandedModel,
    DomainFloorRoomFilterModel,
    DomainFloorRoomResponseModel,
    DomainFloorRoomUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class FloorRoomRepositoryImpl(FloorRoomRepositoryInterface, BaseMySqlRepository):
    """Implementation of Floor Room Relation repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session (required)
        """
        if db_session is None:
            raise ValueError("db_session is required")
        BaseMySqlRepository.__init__(self, db_session)

    def get_by_id(self, floor_room_relation_id: str, include_related: bool = False) -> Optional[DomainFloorRoomResponseModel]:
        """
        Get floor room relation by ID.

        Args:
            floor_room_relation_id: ID of the floor room relation to retrieve
            include_related: Whether to include related floor and room data

        Returns:
            Domain model or None if not found
        """
        query = self.session.query(FloorRoom)

        if include_related:
            query = query.options(
                joinedload(FloorRoom.floor),
                joinedload(FloorRoom.room)
            )

        relation = query.filter(FloorRoom.id == floor_room_relation_id).first()

        if relation is None:
            return None

        if include_related:
            return DomainFloorRoomExpandedModel(
                id=relation.id,
                floor_id=relation.floor_id,
                room_id=relation.room_id,
                background_image_size=relation.background_image_size,
                background_image_path=relation.background_image_path,
                points_pt=relation.points_pt,
                floor=self._floor_to_dto(relation.floor) if hasattr(relation, 'floor') and relation.floor else None,
                room=self._room_to_dto(relation.room) if hasattr(relation, 'room') and relation.room else None,
                created_at=datetime.now(),  # TODO: Use actual timestamps from DB
                updated_at=datetime.now(),
                deleted_at=None,
            )
        else:
                    return DomainFloorRoomResponseModel(
            id=relation.id,
            floor_id=relation.floor_id,
            room_id=relation.room_id,
            background_image_size=relation.background_image_size,
            background_image_path=relation.background_image_path,
            points_pt=relation.points_pt,
            created_at=datetime.now(),  # TODO: Use actual timestamps from DB
            updated_at=datetime.now(),
            deleted_at=None,
        )

    def get_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainFloorRoomFilterModel] = None,
        include_related: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainFloorRoomResponseModel], int, int]:
        """
        Get floor room relations with pagination and optional filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters
            include_related: Whether to include related floor and room data
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (floor room relations as domain models, total count, total pages)
        """
        # Build query
        query = self.session.query(FloorRoom)

        if include_related:
            query = query.options(
                joinedload(FloorRoom.floor),
                joinedload(FloorRoom.room)
            )

        # Apply filters
        if filter_params:
            if filter_params.floor_id:
                query = query.filter(FloorRoom.floor_id == filter_params.floor_id)
            if filter_params.room_id:
                query = query.filter(FloorRoom.room_id == filter_params.room_id)

        # Get total count
        total_count = query.count()

        # Apply pagination
        if not fetchAll:
            query = query.order_by(FloorRoom.id).offset((page - 1) * count_per_page).limit(count_per_page)

        relations = query.all()

        # Calculate total pages
        total_pages = (total_count + count_per_page - 1) // count_per_page if total_count > 0 else 0

        # Convert to domain models
        domain_relations = []
        for relation in relations:
            if include_related:
                domain_relations.append(
                    DomainFloorRoomExpandedModel(
                        id=relation.id,
                        floor_id=relation.floor_id,
                        room_id=relation.room_id,
                        background_image_size=relation.background_image_size,
                        background_image_path=relation.background_image_path,
                        points_pt=relation.points_pt,
                        floor=self._floor_to_dto(relation.floor) if hasattr(relation, 'floor') and relation.floor else None,
                        room=self._room_to_dto(relation.room) if hasattr(relation, 'room') and relation.room else None,
                        created_at=datetime.now(),  # TODO: Use actual timestamps from DB
                        updated_at=datetime.now(),
                        deleted_at=None,
                    )
                )
            else:
                domain_relations.append(
                    DomainFloorRoomResponseModel(
                        id=relation.id,
                        floor_id=relation.floor_id,
                        room_id=relation.room_id,
                        background_image_size=relation.background_image_size,
                        background_image_path=relation.background_image_path,
                        points_pt=relation.points_pt,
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
        filter_params: Optional[DomainFloorRoomFilterModel] = None,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainFloorRoomResponseModel], int, int]:
        """
        Get floor room relations with expanded related data.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filter parameters
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (floor room relations, total count, total pages)
        """
        return self.get_paginated(page, count_per_page, filter_params, include_related=True, fetchAll=fetchAll)

    def create(self, floor_room_relation_data: DomainFloorRoomCreateModel) -> DomainFloorRoomResponseModel:
        """
        Create a new floor room relation.

        Args:
            floor_room_relation_data: Domain model with floor room relation creation data

        Returns:
            Created floor room relation as domain model
        """
        # Create relation
        new_relation = FloorRoom(
            floor_id=floor_room_relation_data.floor_id,
            room_id=floor_room_relation_data.room_id,
            background_image_size=floor_room_relation_data.background_image_size,
            background_image_path=floor_room_relation_data.background_image_path,
            points_pt=floor_room_relation_data.points_pt
        )

        # Save to database
        self.session.add(new_relation)
        self.session.flush()

        floor_room_response = DomainFloorRoomResponseModel(
            id=new_relation.id,
            floor_id=new_relation.floor_id,
            room_id=new_relation.room_id,
            background_image_size=new_relation.background_image_size,
            background_image_path=new_relation.background_image_path,
            points_pt=new_relation.points_pt,
            created_at=datetime.now(),  # TODO: Use actual timestamps from DB
            updated_at=datetime.now(),
            deleted_at=None,
        )

        # Commit transaction
        self.session.commit()

        return floor_room_response

    def update(self, floor_room_relation_data: DomainFloorRoomUpdateModel) -> DomainFloorRoomResponseModel:
        """
        Update an existing floor room relation.

        Args:
            floor_room_relation_data: Domain model with floor room relation update data

        Returns:
            Updated floor room relation as domain model

        Raises:
            ValueError: If floor room relation not found
        """
        # Get relation
        floor_room_relation_to_update = self.session.query(FloorRoom).filter(FloorRoom.id == floor_room_relation_data.id).first()

        if floor_room_relation_to_update is None:
            raise ValueError("Floor Room Relation not found or already deleted")

        # Update floor room relation fields
        if floor_room_relation_data.floor_id is not None:
            floor_room_relation_to_update.floor_id = floor_room_relation_data.floor_id

        if floor_room_relation_data.room_id is not None:
            floor_room_relation_to_update.room_id = floor_room_relation_data.room_id

        if floor_room_relation_data.background_image_size is not None:
            # Convert BackgroundImageSize domain object to dict for JSON storage
            if hasattr(floor_room_relation_data.background_image_size, 'dict'):
                floor_room_relation_to_update.background_image_size = floor_room_relation_data.background_image_size.dict()
            else:
                floor_room_relation_to_update.background_image_size = floor_room_relation_data.background_image_size

        if floor_room_relation_data.background_image_path is not None:
            floor_room_relation_to_update.background_image_path = floor_room_relation_data.background_image_path

        if floor_room_relation_data.points_pt is not None:
            # Direct assignment - points_pt is already a list
            floor_room_relation_to_update.points_pt = floor_room_relation_data.points_pt

        # Save to database
        self.session.flush()

        floor_room_relation_model = DomainFloorRoomResponseModel(
            id=floor_room_relation_to_update.id,
            floor_id=floor_room_relation_to_update.floor_id,
            room_id=floor_room_relation_to_update.room_id,
            background_image_size=floor_room_relation_to_update.background_image_size,
            background_image_path=floor_room_relation_to_update.background_image_path,
            points_pt=floor_room_relation_to_update.points_pt,
            created_at=datetime.now(),  # TODO: Use actual timestamps from DB
            updated_at=datetime.now(),
            deleted_at=None,
        )

        # Commit changes to database
        self.session.commit()
        return floor_room_relation_model

    def delete(self, floor_room_relation_id: str) -> None:
        """
        Delete a floor room relation by ID.

        Args:
            floor_room_relation_id: ID of the floor room relation to delete

        Raises:
            ValueError: If floor room relation not found
        """
        # Get relation
        relation = self.session.query(FloorRoom).filter(FloorRoom.id == floor_room_relation_id).first()

        if relation is None:
            raise ValueError("Floor Room Relation not found")

        # Delete relation (hard delete)
        self.session.delete(relation)
        # Commit transaction
        self.session.commit()

    def exists_by_floor_and_room(self, floor_id: str, room_id: str, exclude_id: Optional[str] = None) -> bool:
        """
        Check if a relation between floor and room already exists.

        Args:
            floor_id: ID of the floor
            room_id: ID of the room
            exclude_id: Optional ID to exclude from the check (for updates)

        Returns:
            True if relation exists, False otherwise
        """
        query = self.session.query(FloorRoom).filter(
            FloorRoom.floor_id == floor_id,
            FloorRoom.room_id == room_id
        )

        if exclude_id:
            query = query.filter(FloorRoom.id != exclude_id)

        return query.first() is not None

    def _floor_to_dto(self, floor: Floor) -> dict:
        """Convert floor to dictionary with camelCase fields for application layer"""
        if not floor:
            return None
        return {
            "id": floor.id,
            "name": floor.name,
            "jobId": floor.job_id,
            "createdAt": floor.created_at if floor.created_at else datetime.now(),
            "updatedAt": floor.updated_at if floor.updated_at else datetime.now(),
            "deletedAt": floor.deleted_at,
        }

    def _room_to_dto(self, room: Room) -> dict:
        """Convert room to dictionary with camelCase fields for application layer"""
        if not room:
            return None
        return {
            "id": room.id,
            "name": room.name,
            "fileId": room.file_id,
            "jobId": room.job_id,
            "generationId": room.generation_id,
            "floorId": room.floor_id,
            "createdAt": room.created_at if room.created_at else datetime.now(),
            "updatedAt": room.updated_at if room.updated_at else datetime.now(),
            "deletedAt": room.deleted_at,
        }

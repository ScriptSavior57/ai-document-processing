import uuid
from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models.floor import Floor
from app.domain.interfaces.floor.floor_repository_interface import (
    FloorRepositoryInterface,
)
from app.domain.models.floor_models import (
    DomainFloorCreateModel,
    DomainFloorFilterModel,
    DomainFloorResponseModel,
    DomainFloorUpdateModel,
)


class FloorRepositoryImpl(FloorRepositoryInterface):
    """Implementation of floor repository using SQLAlchemy."""

    def __init__(self, db_session: Session):
        """
        Initialize the repository with a database session.

        Args:
            db_session: The SQLAlchemy session to use for database operations
        """
        if db_session is None:
            raise ValueError("db_session is required")
        self._db = db_session

    def _to_domain_model(self, floor: Floor) -> DomainFloorResponseModel:
        """Convert SQLAlchemy model to domain model."""
        # Convert database enum to domain enum
        uploaded_drawing_type = None
        if floor.uploaded_drawing_type:
            uploaded_drawing_type = floor.uploaded_drawing_type

        return DomainFloorResponseModel(
            id=floor.id,
            name=floor.name,
            job_id=floor.job_id,
            uploaded_drawing_type=uploaded_drawing_type,
            created_at=floor.created_at,
            updated_at=floor.updated_at,
            deleted_at=floor.deleted_at,
        )

    def get_by_id(self, floor_id: str) -> Optional[DomainFloorResponseModel]:
        """Get a floor by id."""
        floor = (
            self._db.query(Floor)
            .filter(Floor.id == floor_id, Floor.deleted_at.is_(None))
            .first()
        )

        if floor is None:
            return None

        return self._to_domain_model(floor)

    def get_list(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainFloorFilterModel] = None,
    ) -> Tuple[List[DomainFloorResponseModel], int]:
        """Get a list of floors with filtering and pagination."""
        # Build the base query
        query = self._db.query(Floor)

        # Apply filters if filter_params is provided
        if filter_params:
            if filter_params.search:
                search_term = f"%{filter_params.search}%"
                query = query.filter(Floor.name.like(search_term))

            if filter_params.job_id:
                query = query.filter(Floor.job_id == filter_params.job_id)

            if filter_params.uploaded_drawing_type:
                # Filter by drawing type enum
                query = query.filter(Floor.uploaded_drawing_type == filter_params.uploaded_drawing_type)

            # Handle soft delete filtering
            if not filter_params.deleted:
                query = query.filter(Floor.deleted_at.is_(None))
        else:
            # Default behavior when no filter_params provided
            query = query.filter(Floor.deleted_at.is_(None))

        # Get total count before pagination
        total_count = query.count()

        # Apply pagination
        offset = (page - 1) * count_per_page
        floors = query.offset(offset).limit(count_per_page).all()

        # Convert to domain models
        domain_floors = [self._to_domain_model(floor) for floor in floors]

        return domain_floors, total_count

    def create(self, floor: DomainFloorCreateModel) -> DomainFloorResponseModel:
        """Create a new floor."""
        try:
            floor_id = str(uuid.uuid4())
            now = datetime.now()

            # Use drawing type enum directly
            new_floor = Floor(
                id=floor_id,
                name=floor.name,
                job_id=floor.job_id,
                uploaded_drawing_type=floor.uploaded_drawing_type,
                created_at=now,
                updated_at=now,
                deleted_at=None,
            )

            self._db.add(new_floor)
            self._db.commit()
            self._db.refresh(new_floor)

            return self._to_domain_model(new_floor)

        except IntegrityError as e:
            self._db.rollback()
            error_message = str(e).lower()
            if "duplicate" in error_message and "name" in error_message:
                raise ValueError("A floor with this name already exists")
            else:
                raise ValueError(f"Database integrity error: {str(e)}")

        except Exception as e:
            self._db.rollback()
            raise ValueError(f"Error creating floor: {str(e)}")

    def update(
        self, floor_id: str, floor: DomainFloorUpdateModel
    ) -> Optional[DomainFloorResponseModel]:
        """Update an existing floor."""
        try:
            existing_floor = (
                self._db.query(Floor)
                .filter(Floor.id == floor_id, Floor.deleted_at.is_(None))
                .first()
            )

            if not existing_floor:
                return None

            # Update fields if provided
            if floor.name is not None:
                existing_floor.name = floor.name

            if floor.job_id is not None:
                existing_floor.job_id = floor.job_id

            if floor.uploaded_drawing_type is not None:
                existing_floor.uploaded_drawing_type = floor.uploaded_drawing_type

            existing_floor.updated_at = datetime.now()

            self._db.commit()
            self._db.refresh(existing_floor)

            return self._to_domain_model(existing_floor)

        except IntegrityError as e:
            self._db.rollback()
            error_message = str(e).lower()
            if "duplicate" in error_message and "name" in error_message:
                raise ValueError("A floor with this name already exists")
            else:
                raise ValueError(f"Database integrity error: {str(e)}")

        except Exception as e:
            self._db.rollback()
            raise ValueError(f"Error updating floor: {str(e)}")

    def soft_delete(self, floor_id: str) -> bool:
        """Soft delete a floor by setting deleted_at."""
        try:
            existing_floor = (
                self._db.query(Floor)
                .filter(Floor.id == floor_id, Floor.deleted_at.is_(None))
                .first()
            )

            if not existing_floor:
                return False

            existing_floor.deleted_at = datetime.now()
            existing_floor.updated_at = datetime.now()

            self._db.commit()
            return True

        except Exception as e:
            self._db.rollback()
            raise ValueError(f"Error soft deleting floor: {str(e)}")

    def permanently_delete(self, floor_id: str) -> bool:
        """Permanently delete a floor from the database."""
        try:
            existing_floor = self._db.query(Floor).filter(Floor.id == floor_id).first()

            if not existing_floor:
                return False

            self._db.delete(existing_floor)
            self._db.commit()
            return True

        except Exception as e:
            self._db.rollback()
            raise ValueError(f"Error permanently deleting floor: {str(e)}")

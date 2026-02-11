import uuid
from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models.equipment import Equipment
from app.domain.interfaces.equipment.equipment_repository_interface import (
    EquipmentRepositoryInterface,
)
from app.domain.models.equipment_models import (
    DomainEquipmentCreateModel,
    DomainEquipmentFilterModel,
    DomainEquipmentPaginationModel,
    DomainEquipmentResponseModel,
    DomainEquipmentUpdateModel,
)


class EquipmentRepositoryImpl(EquipmentRepositoryInterface):
    """Implementation of equipment repository using SQLAlchemy."""

    def __init__(self, db_session: Session):
        if db_session is None:
            raise ValueError("db_session is required")
        self._db = db_session

    def _map_to_domain_model(self, equipment: Equipment) -> DomainEquipmentResponseModel:
        """Map DB entity to domain model."""
        return DomainEquipmentResponseModel(
            id=equipment.id,
            name=equipment.name,
            status=equipment.status,
            code=equipment.code,
            extracted_type=equipment.extracted_type,
            uploaded_drawing_type=equipment.uploaded_drawing_type,
            file_id=equipment.file_id,
            job_id=equipment.job_id,
            generation_id=equipment.generation_id,
            table_figure_id=equipment.table_figure_id,
            room_id=equipment.room_id,
            created_at=equipment.created_at,
            updated_at=equipment.updated_at,
            deleted_at=equipment.deleted_at,
        )

    def get_by_id(self, equipment_id: str) -> Optional[DomainEquipmentResponseModel]:
        """Get an equipment by id."""
        equipment = (
            self._db.query(Equipment)
            .filter(Equipment.id == equipment_id, Equipment.deleted_at.is_(None))
            .first()
        )

        if equipment is None:
            return None

        return self._map_to_domain_model(equipment)

    def get_all(self) -> List[DomainEquipmentResponseModel]:
        """
        Get all equipments that are not soft-deleted.

        Returns:
            List of domain models

        Raises:
            Exception: On database error, logs and returns empty list
        """
        try:
            # Get all equipments
            equipments = self._db.query(Equipment).filter(Equipment.deleted_at.is_(None)).all()

            # Convert to domain models
            return [self._map_to_domain_model(equipment) for equipment in equipments]
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching all equipments: {e}", exc_info=True)
            return []

    def get_paginated(
        self,
        pagination: DomainEquipmentPaginationModel,
        filter_params: Optional[DomainEquipmentFilterModel] = None,
    ) -> Tuple[List[DomainEquipmentResponseModel], int]:
        """
        Get equipments with pagination and optional filtering.

        Args:
            pagination: Domain pagination model with page and count_per_page
            filter_params: Optional filter parameters

        Returns:
            Tuple of (list of domain models, total count)

        Raises:
            Exception: On database error, logs and returns empty result
        """
        try:
            # Start with base query
            query = self._db.query(Equipment)

            # Handle deleted filter with clearer logic
            if filter_params and hasattr(filter_params, 'deleted') and filter_params.deleted is not None:
                if filter_params.deleted:
                    # deleted=true: Show only deleted items
                    query = query.filter(Equipment.deleted_at.isnot(None))
                else:
                    # deleted=false: Show only non-deleted items
                    query = query.filter(Equipment.deleted_at.is_(None))
            else:
                # Default behavior: Show only non-deleted items
                query = query.filter(Equipment.deleted_at.is_(None))

            # Apply filters if provided
            if filter_params:
                if filter_params.search:
                    # Search in both name and code fields
                    from sqlalchemy import or_
                    query = query.filter(
                        or_(
                            Equipment.name.ilike(f"%{filter_params.search}%"),
                            Equipment.code.ilike(f"%{filter_params.search}%")
                        )
                    )

                if filter_params.job_id:
                    query = query.filter(Equipment.job_id == filter_params.job_id)

                if filter_params.generation_id:
                    query = query.filter(
                        Equipment.generation_id == filter_params.generation_id
                    )

                if filter_params.table_figure_id:
                    query = query.filter(Equipment.table_figure_id == filter_params.table_figure_id)

                if filter_params.room_id:
                    query = query.filter(Equipment.room_id == filter_params.room_id)

            # Get total count for pagination
            total_count = query.count()

            # Apply pagination
            offset = (pagination.page - 1) * pagination.count_per_page
            equipments = (
                query.offset(offset)
                .limit(pagination.count_per_page)
                .all()
            )

            # Map to domain models
            result = [self._map_to_domain_model(equipment) for equipment in equipments]

            return result, total_count
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching paginated equipments: {e}", exc_info=True)
            return [], 0

    def create(self, equipment: DomainEquipmentCreateModel) -> DomainEquipmentResponseModel:
        """Create a new Equipment."""
        try:
            equipment_id = str(uuid.uuid4())
            now = datetime.now()

            new_equipment = Equipment(
                id=equipment_id,
                name=equipment.name,
                status=equipment.status,
                code=equipment.code,
                extracted_type=equipment.extracted_type,
                uploaded_drawing_type=equipment.uploaded_drawing_type,
                file_id=equipment.file_id,
                job_id=equipment.job_id,
                generation_id=equipment.generation_id,
                table_figure_id=equipment.table_figure_id,
                room_id=equipment.room_id,
                created_at=now,
                updated_at=now,
            )

            self._db.add(new_equipment)
            self._db.commit()
            self._db.refresh(new_equipment)

            # Use the mapping method for consistency
            return self._map_to_domain_model(new_equipment)
        except IntegrityError as e:
            self._db.rollback()
            error_msg = str(e)
            if "foreign key constraint fails" in error_msg.lower():
                if "file_id" in error_msg and equipment.file_id:
                    raise ValueError(f"File with ID {equipment.file_id} does not exist")
                elif "job_id" in error_msg and equipment.job_id:
                    raise ValueError(
                        f"Job with ID {equipment.job_id} does not exist"
                    )
                elif "generation_id" in error_msg and equipment.generation_id:
                    raise ValueError(
                        f"Generation with ID {equipment.generation_id} does not exist"
                    )
                elif "table_figure_id" in error_msg and equipment.table_figure_id:
                    raise ValueError(
                        f"Table figure with ID {equipment.table_figure_id} does not exist"
                    )
                elif "room_id" in error_msg and equipment.room_id:
                    raise ValueError(f"Room with ID {equipment.room_id} does not exist")
            raise ValueError(f"Database integrity error: {error_msg}")
        except Exception as e:
            self._db.rollback()
            raise ValueError(f"Failed to create equipment: {str(e)}")

    def update(
        self, equipment_id: str, equipment: DomainEquipmentUpdateModel
    ) -> Optional[DomainEquipmentResponseModel]:
        """Update an existing Equipment."""
        try:
            existing_equipment = (
                self._db.query(Equipment)
                .filter(Equipment.id == equipment_id, Equipment.deleted_at.is_(None))
                .first()
            )

            if not existing_equipment:
                return None

            if equipment.name is not None:
                existing_equipment.name = equipment.name
            if equipment.status is not None:
                existing_equipment.status = equipment.status
            if equipment.code is not None:
                existing_equipment.code = equipment.code
            if equipment.extracted_type is not None:
                existing_equipment.extracted_type = equipment.extracted_type
            if equipment.uploaded_drawing_type is not None:
                existing_equipment.uploaded_drawing_type = equipment.uploaded_drawing_type
            if equipment.file_id is not None:
                existing_equipment.file_id = equipment.file_id
            if equipment.job_id is not None:
                existing_equipment.job_id = equipment.job_id
            if equipment.generation_id is not None:
                existing_equipment.generation_id = equipment.generation_id
            if equipment.table_figure_id is not None:
                existing_equipment.table_figure_id = equipment.table_figure_id
            if equipment.room_id is not None:
                existing_equipment.room_id = equipment.room_id

            existing_equipment.updated_at = datetime.now()

            self._db.commit()
            return self._map_to_domain_model(existing_equipment)
        except IntegrityError as e:
            self._db.rollback()
            error_msg = str(e)

            if "foreign key constraint fails" in error_msg.lower():
                if "file_id" in error_msg and equipment.file_id:
                    raise ValueError(f"File with ID {equipment.file_id} does not exist")
                elif "job_id" in error_msg and equipment.job_id:
                    raise ValueError(
                        f"Job with ID {equipment.job_id} does not exist"
                    )
                elif "generation_id" in error_msg and equipment.generation_id:
                    raise ValueError(
                        f"Generation with ID {equipment.generation_id} does not exist"
                    )
                elif "table_figure_id" in error_msg and equipment.table_figure_id:
                    raise ValueError(
                        f"Table figure with ID {equipment.table_figure_id} does not exist"
                    )
                elif "room_id" in error_msg and equipment.room_id:
                    raise ValueError(f"Room with ID {equipment.room_id} does not exist")

            raise ValueError(f"Database integrity error: {error_msg}")
        except Exception as e:
            self._db.rollback()
            raise ValueError(f"Failed to update equipment: {str(e)}")

    def delete(self, equipment_id: str) -> None:
        """
        Soft delete an equipment by setting the deleted_at timestamp.

        Args:
            equipment_id: ID of the equipment to soft delete

        Raises:
            Exception: Database errors (after rollback)
        """
        try:
            # First check if equipment exists (regardless of deleted_at status)
            equipment = self._db.query(Equipment).filter(Equipment.id == equipment_id).first()

            if not equipment:
                # equipment doesn't exist at all - this could be considered an error
                # but for idempotent behavior, we'll just return without error
                return

            # If equipment is already soft-deleted, do nothing (idempotent operation)
            if equipment.deleted_at is not None:
                return

            # equipment exists and is not deleted, so soft delete it
            equipment.deleted_at = datetime.now()
            equipment.updated_at = datetime.now()  # Update the updated_at timestamp too
            self._db.commit()
        except Exception as e:
            self._db.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error soft deleting equipment: {e}", exc_info=True)
            raise

    def hard_delete(self, equipment_id: str) -> None:
        """
        Permanently delete an equipment by id from the database.

        Args:
            equipment_id: ID of the equipment to permanently delete

        Raises:
            Exception: Database errors (after rollback)
        """
        try:
            equipment = self._db.query(Equipment).filter(Equipment.id == equipment_id).first()

            if equipment:
                self._db.delete(equipment)
                self._db.commit()
        except Exception as e:
            self._db.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error hard deleting equipment: {e}", exc_info=True)
            raise

    # Legacy methods - maintained for backward compatibility
    def soft_delete(self, equipment_id: str) -> bool:
        """
        Legacy method - use delete() instead.
        Soft delete an equipment by setting the deleted_at timestamp.

        Args:
            equipment_id: ID of the equipment to soft delete

        Returns:
            True if equipment was found and deleted, False if equipment doesn't exist
        """
        try:
            # First check if equipment exists (regardless of deleted_at status)
            equipment = self._db.query(Equipment).filter(Equipment.id == equipment_id).first()

            if not equipment:
                return False  # equipment doesn't exist at all

            # If equipment is already soft-deleted, return True (idempotent operation)
            if equipment.deleted_at is not None:
                return True

            # equipment exists and is not deleted, so soft delete it
            equipment.deleted_at = datetime.now()
            equipment.updated_at = datetime.now()  # Update the updated_at timestamp too
            self._db.commit()

            return True
        except Exception:
            self._db.rollback()
            return False

    def permanently_delete(self, equipment_id: str) -> bool:
        """
        Legacy method - use hard_delete() instead.
        Permanently delete an equipment by id from the database.

        Args:
            equipment_id: ID of the equipment to permanently delete

        Returns:
            True if equipment was found and deleted, False otherwise
        """
        try:
            equipment = self._db.query(Equipment).filter(Equipment.id == equipment_id).first()

            if not equipment:
                return False

            self._db.delete(equipment)
            self._db.commit()

            return True
        except Exception:
            self._db.rollback()
            return False

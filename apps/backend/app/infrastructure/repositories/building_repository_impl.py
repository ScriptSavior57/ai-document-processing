from datetime import datetime
from typing import List, Optional, Tuple
from uuid import uuid4

from sqlalchemy import delete, func, select, text
from sqlalchemy.orm import Session

from app.db.models.associations import BuildingJobRelation, JobUser
from app.db.models.building import Building
from app.db.models.drawing import Drawing
from app.db.models.job import Job
from app.domain.interfaces.building.building_repository_interface import (
    BuildingRepositoryInterface,
)
from app.domain.models.building_models import (
    DomainBuildingCreateModel,
    DomainBuildingFilterModel,
    DomainBuildingPaginationModel,
    DomainBuildingResponseModel,
    DomainBuildingUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class BuildingRepositoryImpl(BuildingRepositoryInterface, BaseMySqlRepository):
    """Implementation of building repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session (required)
        """
        if db_session is None:
            raise ValueError("db_session is required")
        BaseMySqlRepository.__init__(self, db_session)

    def _to_domain_model(self, building: Building, jobs: List[Job] = None) -> DomainBuildingResponseModel:
        """
        Convert DB model to domain model.

        Args:
            building: Building DB model
            jobs: Optional list of related Job DB models

        Returns:
            Domain model representation of building with relationships
        """
        jobs_data = []
        if jobs:
            for job in jobs:
                jobs_data.append({
                    "id": job.id,
                    "name": job.name,
                    "status": str(job.status.value) if job.status else None,
                    "summary": job.summary,
                    "description": job.description,
                    "year_built": job.year_built,
                    "created_at": job.created_at,
                    "updated_at": job.updated_at,
                    "deleted_at": job.deleted_at,
                })

        return DomainBuildingResponseModel(
            id=building.id,
            name=building.name,
            created_at=building.created_at,
            updated_at=building.updated_at,
            deleted_at=building.deleted_at,
            jobs=jobs_data,
        )

    def get_by_id(self, building_id: str) -> Optional[DomainBuildingResponseModel]:
        """
        Get a building by its ID with related jobs and drawings.

        Args:
            building_id: ID of the building to retrieve

        Returns:
            Domain model with relationships or None if not found

        Raises:
            Exception: On database error, logs and returns None
        """
        try:
            # Get building
            building = self.session.execute(
                select(Building).where(Building.id == building_id, Building.deleted_at.is_(None))
            ).scalar_one_or_none()

            if not building:
                return None

            # Get related jobs
            jobs = self.session.execute(
                select(Job)
                .join(
                    BuildingJobRelation,
                    Job.id == BuildingJobRelation.c.job_id
                )
                .where(
                    BuildingJobRelation.c.building_id == building_id,
                    Job.deleted_at.is_(None)
                )
            ).scalars().all()

            # Convert to domain model
            return self._to_domain_model(building, jobs)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching building by ID: {e}", exc_info=True)
            return None

    def get_all(self) -> List[DomainBuildingResponseModel]:
        """
        Get all buildings that are not soft-deleted.

        Returns:
            List of domain models with relationships

        Raises:
            Exception: On database error, logs and returns empty list
        """
        try:
            # Get all buildings
            buildings = self.session.execute(
                select(Building).where(Building.deleted_at.is_(None))
            ).scalars().all()

            result = []
            for building in buildings:
                # For each building, get related data
                building_data = self.get_by_id(building.id)
                if building_data:
                    result.append(building_data)

            return result
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching all buildings: {e}", exc_info=True)
            return []

    def get_paginated(
        self,
        pagination: DomainBuildingPaginationModel,
        filter_params: Optional[DomainBuildingFilterModel] = None,
        sortBy: Optional[List[str]] = None,
        deleted: bool = False,
        user_id: Optional[str] = None,
        user_role: Optional[str] = None
    ) -> Tuple[List[DomainBuildingResponseModel], int]:
        """
        Get buildings with pagination and optional filtering.

        Args:
            pagination: Domain pagination model with page and count_per_page
            filter_params: Optional filter parameters
            sortBy: Optional sort parameters
            deleted: Whether to include soft-deleted buildings
            user_id: Filter buildings by user's job associations
            user_role: User role for permission-based filtering

        Returns:
            Tuple of (list of domain models, total count)

        Raises:
            Exception: On database error, logs and returns empty result
        """
        try:
            # Base query
            base_query = select(Building)

            # Filter by deleted status unless explicitly including deleted
            if not deleted:
                base_query = base_query.where(Building.deleted_at.is_(None))

            # Track if we've already joined BuildingJobRelation to avoid duplicate joins
            building_job_joined = False

            # Apply filters if provided
            if filter_params:
                if filter_params.name:
                    base_query = base_query.where(Building.name.ilike(f"%{filter_params.name}%"))
                if filter_params.job_id:
                    # Join to building_job relation
                    base_query = base_query.join(
                        BuildingJobRelation,
                        Building.id == BuildingJobRelation.c.building_id
                    ).where(BuildingJobRelation.c.job_id == filter_params.job_id)
                    building_job_joined = True

            # Filter by user_id based on role (similar to job repository)
            # ADMINISTRATOR: not allowed to see all buildings (no filter)
            if user_role == "ADMINISTRATOR":
                return [], 0
            # MANAGER/EDITOR: only see buildings linked to jobs they have access to
            if user_id and user_role and user_role != "ADMINISTRATOR":
                # Join Building -> BuildingJobRelation -> Job -> JobUser to filter by user's jobs
                if not building_job_joined:
                    base_query = base_query.join(
                        BuildingJobRelation,
                        Building.id == BuildingJobRelation.c.building_id
                    )

                base_query = base_query.join(
                    Job,
                    BuildingJobRelation.c.job_id == Job.id
                ).join(
                    JobUser,
                    Job.id == JobUser.job_id
                ).where(
                    JobUser.user_id == user_id,
                    Job.deleted_at.is_(None)  # Only include non-deleted jobs
                )

            # Apply sorting
            if sortBy:
                # Since we now only pass one sort item at a time, simplify the logic
                sort_item = sortBy[0]  # Get the single sort item
                column_name, *direction = sort_item.split(":")
                sort_direction = direction[0] if direction else "asc"

                if hasattr(Building, column_name):
                    column = getattr(Building, column_name)
                    if sort_direction == "desc":
                        base_query = base_query.order_by(column.desc())
                    else:
                        base_query = base_query.order_by(column.asc())
            else:
                # Default sort: created_at desc if no sort specified
                base_query = base_query.order_by(Building.created_at.desc())

            # Count total matching rows (for pagination metadata)
            count_query = select(func.count()).select_from(base_query.subquery())
            total = self.session.execute(count_query).scalar_one()

            # Apply pagination
            offset = (pagination.page - 1) * pagination.count_per_page
            limit = pagination.count_per_page

            # Final query with pagination
            buildings = self.session.execute(
                base_query.offset(offset).limit(limit)
            ).scalars().all()

            # Get full data for each building
            result = []
            for building in buildings:
                building_data = self.get_by_id(building.id)
                if building_data:
                    result.append(building_data)

            return result, total
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching paginated buildings: {e}", exc_info=True)
            return [], 0

    def get_buildings_by_job_id(self, job_id: str) -> List[DomainBuildingResponseModel]:
        """
        Get all buildings associated with a specific job.

        Args:
            job_id: ID of the job to filter buildings by

        Returns:
            List of domain models with relationships

        Raises:
            Exception: On database error, logs and returns empty list
        """
        try:
            # Get all buildings associated with the job (excluding deleted buildings)
            buildings = self.session.execute(
                select(Building)
                .join(BuildingJobRelation)
                .where(
                    BuildingJobRelation.c.job_id == job_id,
                    Building.deleted_at.is_(None)
                )
            ).scalars().all()

            # Convert to domain models
            return [self._to_domain_model(building) for building in buildings]
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching buildings for job {job_id}: {e}", exc_info=True)
            return []

    def create(self, building_data: DomainBuildingCreateModel) -> DomainBuildingResponseModel:
        """
        Create a new building.

        Args:
            building_data: Domain model with building creation data

        Returns:
            Created building as domain model

        Raises:
            ValueError: If building with same ID already exists
            Exception: Other database errors (after rollback)
        """
        try:
            new_building = Building(
                id=str(uuid4()),
                name=building_data.name,
                created_at=datetime.now(),
                updated_at=datetime.now(),
                deleted_at=None,
            )
            self.session.add(new_building)
            self.session.commit()
            self.session.refresh(new_building)

            return self._to_domain_model(new_building)
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error creating building: {e}", exc_info=True)
            raise

    def update(self, building_data: DomainBuildingUpdateModel) -> DomainBuildingResponseModel:
        """
        Update an existing building.

        Args:
            building_data: Domain model with building update data

        Returns:
            Updated building as domain model

        Raises:
            ValueError: If building not found
            Exception: Other database errors (after rollback)
        """
        try:
            building = self.session.execute(
                select(Building).where(Building.id == building_data.id)
            ).scalar_one_or_none()

            if not building:
                raise ValueError(f"Building with id {building_data.id} not found")

            building.name = building_data.name
            building.updated_at = datetime.now()

            self.session.add(building)
            self.session.commit()
            self.session.refresh(building)

            return self.get_by_id(building.id)
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error updating building: {e}", exc_info=True)
            raise

    def delete(self, building_id: str) -> None:
        """
        Soft delete a building by ID.

        Args:
            building_id: ID of the building to delete

        Raises:
            Exception: Database errors (after rollback)
        """
        try:
            building = self.session.execute(
                select(Building).where(Building.id == building_id)
            ).scalar_one_or_none()

            if building:
                building.deleted_at = datetime.now()
                self.session.add(building)
                self.session.commit()
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error deleting building: {e}", exc_info=True)
            raise

    def soft_delete(self, building_id: str) -> bool:
        """
        Soft delete a building by ID and automatically cascade to related drawings.

        Args:
            building_id: ID of the building to soft delete

        Returns:
            True if successful, False if building not found

        Raises:
            Exception: Database errors (after rollback)
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            building = self.session.execute(
                select(Building).where(Building.id == building_id, Building.deleted_at.is_(None))
            ).scalar_one_or_none()

            if not building:
                return False

            # Soft delete the building
            building.deleted_at = datetime.now()
            self.session.add(building)

            # Automatically cascade soft delete to related drawings
            drawings_to_delete = self.session.query(Drawing).join(
                Job, Drawing.job_id == Job.id
            ).join(
                BuildingJobRelation, Job.id == BuildingJobRelation.c.job_id
            ).filter(
                BuildingJobRelation.c.building_id == building_id,
                Drawing.deleted_at.is_(None),
                Job.deleted_at.is_(None)
            ).all()

            for drawing in drawings_to_delete:
                drawing.deleted_at = datetime.now()
                self.session.add(drawing)

            if drawings_to_delete:
                logger.info(f"Auto-cascaded soft delete to {len(drawings_to_delete)} drawings for building {building_id}")

            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            logger.error(f"Error soft deleting building: {e}", exc_info=True)
            raise

    def hard_delete(self, building_id: str) -> None:
        """
        Hard delete a building by ID.

        Args:
            building_id: ID of the building to permanently delete

        Raises:
            ValueError: If the building has relationships that prevent deletion
            Exception: Other database errors (after rollback)
        """
        import logging
        logger = logging.getLogger(__name__)

        try:

            # First check if building exists (regardless of soft-delete status)
            building = self.session.execute(
                select(Building).where(Building.id == building_id)
            ).scalar_one_or_none()

            if not building:
                raise ValueError(f"Building with ID {building_id} not found")

            # Check if this building has associated drawings (only active ones)
            # Note: Drawings are related to jobs, not directly to buildings
            drawing_count = self.session.query(Drawing).join(
                Job, Drawing.job_id == Job.id
            ).join(
                BuildingJobRelation, Job.id == BuildingJobRelation.c.job_id
            ).filter(
                BuildingJobRelation.c.building_id == building_id,
                Drawing.deleted_at.is_(None),
                Job.deleted_at.is_(None)
            ).count()

            if drawing_count > 0:
                raise ValueError(f"Cannot hard delete building: it has {drawing_count} active drawings (through associated jobs). Please soft-delete or hard-delete the drawings first.")

            # Check for other associations that might exist (only active ones)
            tables_to_check = ["rooms", "floors", "equipments"]
            active_dependencies = []

            for table in tables_to_check:
                try:
                    count_query = text(f"SELECT COUNT(*) FROM {table} WHERE building_id = :building_id AND deleted_at IS NULL")
                    count_result = self.session.execute(count_query, {"building_id": building_id}).scalar()
                    if count_result and count_result > 0:
                        active_dependencies.append(f"{count_result} active {table}")
                except Exception as inner_e:
                    # If the table doesn't exist or doesn't have building_id column, continue
                    logger.debug(f"Error checking {table} for building associations: {str(inner_e)}")
                    continue

            if active_dependencies:
                dependency_list = ", ".join(active_dependencies)
                raise ValueError(f"Cannot hard delete building: it has {dependency_list}. Please soft-delete or hard-delete these dependencies first.")

            # If we get here, we can delete the building
            # First remove any job associations
            self.session.execute(
                delete(BuildingJobRelation).where(
                    BuildingJobRelation.c.building_id == building_id
                )
            )

            # Then delete the building itself
            self.session.delete(building)
            self.session.commit()
            logger.info(f"Building {building_id} permanently deleted")

        except ValueError as ve:
            # Re-raise ValueError to maintain specific error messages
            self.session.rollback()
            logger.warning(f"Building deletion rejected: {str(ve)}")
            raise ve
        except Exception as e:
            self.session.rollback()
            logger.error(f"Error hard deleting building: {e}", exc_info=True)
            # Check if this is a foreign key constraint violation
            error_msg = str(e).lower()
            if "foreign key constraint" in error_msg or "constraint fails" in error_msg:
                raise ValueError("Cannot delete building: it has associated records in other tables.")
            raise

    def add_job_to_building(self, building_id: str, job_id: str) -> bool:
        """
        Add a job to a building's jobs.

        Args:
            building_id: ID of the building
            job_id: ID of the job to add

        Returns:
            True if association was created, False if building or job not found

        Raises:
            Exception: Database errors (handled, returns False)
        """
        try:
            # Check if building exists
            building = self.session.execute(
                select(Building).where(Building.id == building_id, Building.deleted_at.is_(None))
            ).scalar_one_or_none()

            if not building:
                return False

            # Check if relation already exists
            relation_exists = self.session.query(BuildingJobRelation).filter(
                BuildingJobRelation.c.building_id == building_id,
                BuildingJobRelation.c.job_id == job_id
            ).first() is not None

            if relation_exists:
                return True

            # Get the job
            job = self.session.execute(
                select(Job).where(Job.id == job_id, Job.deleted_at.is_(None))
            ).scalar_one_or_none()

            if not job:
                return False

            # Create the association
            from sqlalchemy import insert
            stmt = insert(BuildingJobRelation).values(
                id=str(uuid4()),
                building_id=building_id,
                job_id=job_id
            )
            self.session.execute(stmt)
            self.session.commit()

            return True
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error adding job to building: {e}", exc_info=True)
            return False

    def remove_job_from_building(self, building_id: str, job_id: str) -> bool:
        """
        Remove a job from a building's jobs.

        Args:
            building_id: ID of the building
            job_id: ID of the job to remove

        Returns:
            True if association was removed, False if not found or error

        Raises:
            Exception: Database errors (handled, returns False)
        """
        try:
            from sqlalchemy import delete

            stmt = delete(BuildingJobRelation).where(
                BuildingJobRelation.c.building_id == building_id,
                BuildingJobRelation.c.job_id == job_id
            )

            result = self.session.execute(stmt)
            self.session.commit()

            return result.rowcount > 0
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error removing job from building: {e}", exc_info=True)
            return False

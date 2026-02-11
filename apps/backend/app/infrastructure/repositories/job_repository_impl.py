from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.db.models.associations import BuildingJob, JobUser
from app.db.models.drawing import Drawing
from app.db.models.generation import Generation
from app.db.models.job import Job
from app.domain.interfaces.job_repository_interface import (
    JobRepositoryInterface,
)
from app.domain.models.generation_models import (
    DomainGenerationResponseModel,
)
from app.domain.models.job_models import (
    DomainJobCreateModel,
    DomainJobResponseModel,
    DomainJobUpdateModel,
)
from app.domain.models.job_user_models import DomainJobUserModel
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository
from app.shared.types.enums import JobStatus, JobUserType, UserRole


class JobRepositoryImpl(JobRepositoryInterface, BaseMySqlRepository):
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

    def get_job(self, job_id: str) -> Optional[DomainJobResponseModel]:
        """
        Get a job by its ID.

        Args:
            job_id: ID of the job to retrieve

        Returns:
            Domain model or None if not found
        """
        from sqlalchemy.orm import selectinload

        job = (
            self.session.query(Job)
            .options(selectinload(Job.generations))
            .filter(Job.id == job_id, Job.deleted_at.is_(None))
            .first()
        )

        if not job:
            return None

        # Convert DB model to domain model
        domain_job = self._to_domain_model(job)

        # Attach generations if they exist
        if hasattr(job, 'generations') and job.generations:
            domain_job.generations = [
                self._generation_to_domain_model(gen)
                for gen in job.generations
                if gen.deleted_at is None
            ]

        return domain_job

    def get_jobs(
        self, limit: Optional[int] = None, offset: Optional[int] = None
    ) -> List[DomainJobResponseModel]:
        """
        Get jobs with optional pagination parameters.

        Args:
            limit: Maximum number of jobs to return
            offset: Number of jobs to skip

        Returns:
            List of domain models
        """
        from sqlalchemy.orm import selectinload

        query = (
            self.session.query(Job)
            .options(selectinload(Job.generations))
            .filter(Job.deleted_at.is_(None))
        )

        if offset is not None:
            query = query.offset(offset)
        if limit is not None:
            query = query.limit(limit)

        jobs = query.all()

        # Convert DB models to domain models with generations
        result = []
        for job in jobs:
            domain_job = self._to_domain_model(job)
            # Attach generations if they exist
            if hasattr(job, 'generations') and job.generations:
                domain_job.generations = [
                    self._generation_to_domain_model(gen)
                    for gen in job.generations
                    if gen.deleted_at is None
                ]
            result.append(domain_job)

        return result

    def get_jobs_count(self) -> int:
        """
        Get total count of non-deleted jobs.

        Returns:
            Total count
        """
        return self.session.query(Job).filter(Job.deleted_at.is_(None)).count()

    def get_jobs_paginated(
        self,
        page: int = 1,
        count_per_page: int = 1000,
        search: Optional[str] = None,
        searchType: Optional[str] = None,
        sortBy: Optional[List[str]] = None,
        deleted: bool = False,
        user_id: Optional[str] = None,
        user_role: Optional[str] = None
    ) -> Tuple[List[DomainJobResponseModel], int]:
        """
        Get jobs with pagination and filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            search: Search term for filtering by name
            sortBy: List of columns to sort by (e.g., ['name:asc', 'created_at:desc'])
            deleted: Whether to include soft-deleted jobs
            user_id: Filter jobs by user association
            user_role: User role for permission-based filtering

        Returns:
            Tuple of (jobs as domain models, total count)
        """
        # Base query
        base_query = self.session.query(Job)

        # Handle deleted filter (default is to exclude deleted items)
        if not deleted:
            # Only include non-deleted items (default behavior)
            base_query = base_query.filter(Job.deleted_at.is_(None))

        # Apply search filter if provided
        if search:
            if searchType == "name":
                # Search by name only
                base_query = base_query.filter(Job.name.ilike(f"%{search}%"))
            elif searchType == "jobNumber":
                # Search by job_code only
                base_query = base_query.filter(Job.job_code.ilike(f"%{search}%"))
            else:
                # Default: search by both name and job_code (fallback for compatibility)
                base_query = base_query.filter(
                    (Job.name.ilike(f"%{search}%")) |
                    (Job.job_code.ilike(f"%{search}%"))
                )

        # Filter by user_id based on role
        # ADMINISTRATOR: see all jobs (no filter)
        # MANAGER/EDITOR: only see jobs linked via job-user relation
        if user_id and user_role and user_role != "ADMINISTRATOR":
            base_query = base_query.join(JobUser).filter(JobUser.user_id == user_id)

        # Count total matching rows (for pagination metadata)
        total = base_query.count()

        # Apply sorting
        if sortBy:
            # Since we now only pass one sort item at a time, simplify the logic
            sort_item = sortBy[0]  # Get the single sort item
            column_name, *direction = sort_item.split(":")
            sort_direction = direction[0] if direction else "asc"

            if hasattr(Job, column_name):
                column = getattr(Job, column_name)
                if sort_direction == "desc":
                    base_query = base_query.order_by(column.desc())
                else:
                    base_query = base_query.order_by(column.asc())
        else:
            # Default sort: created_at desc if no sort specified
            base_query = base_query.order_by(Job.created_at.desc())

        # Apply pagination
        offset = (page - 1) * count_per_page

        # Use selectinload to eager load generations in the base query
        # This will fetch all generations in a single additional query after the main query
        # More efficient than separate queries - SQLAlchemy handles the batching automatically
        from sqlalchemy.orm import selectinload

        # Add eager loading for generations - this is part of the base_query execution
        base_query = base_query.options(selectinload(Job.generations))

        # Final query with pagination - generations are automatically loaded via selectinload
        # SQLAlchemy will execute: 1) main query for jobs, 2) one additional query for all generations
        jobs = base_query.offset(offset).limit(count_per_page).all()

        # Convert to domain models with generations
        # Generations are already loaded via selectinload, so we can access job.generations directly
        result = []
        for job in jobs:
            domain_job = self._to_domain_model(job)
            # Attach generations if they exist (already loaded by selectinload)
            # Filter out deleted generations
            if hasattr(job, 'generations') and job.generations:
                domain_job.generations = [
                    self._generation_to_domain_model(gen)
                    for gen in job.generations
                    if gen.deleted_at is None
                ]
            result.append(domain_job)
        print(f"Found {result} jobs with generations")
        return result, total

    def create_job(
        self, job: DomainJobCreateModel, user_id: str
    ) -> DomainJobResponseModel:
        """
        Create a new job and automatically create a generation for it.

        Args:
            job: Domain model with job creation data

        Returns:
            Created job as domain model
        """
        import logging
        from uuid import uuid4

        logger = logging.getLogger(__name__)

        new_job = Job(
            name=job.name,
            description=job.description,
            year_built=job.year_built,
            status=JobStatus.NEW,
            summary="",
            jvm_client_code=job.jvm_client_code,
            client_name=job.client_name,
            job_code=job.job_code,
        )
        self.session.add(new_job)
        self.session.flush()  # Flush to get the job ID without committing

        # Automatically create a generation for the new job
        try:
            logger.info(f"Automatically creating generation for new job {new_job.id}")
            new_generation = Generation(
                id=str(uuid4()),
                job_id=new_job.id,
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            self.session.add(new_generation)
            logger.info(f"Created generation {new_generation.id} for job {new_job.id}")
        except Exception as e:
            logger.error(f"Error creating generation for job {new_job.id}: {e}", exc_info=True)
            self.session.rollback()
            raise

        # Commit both job and generation together
        self.session.commit()
        self.session.refresh(new_job)

        # Convert DB model to domain model
        return self._to_domain_model(new_job)

    def update_job(
        self, job_id: str, job: DomainJobUpdateModel
    ) -> Optional[DomainJobResponseModel]:
        """
        Update an existing job.

        Args:
            job_id: ID of the job to update
            job: Domain model with job update data

        Returns:
            Updated job as domain model or None if not found
        """
        # Find existing job
        existing_job = (
            self.session.query(Job)
            .filter(Job.id == job_id, Job.deleted_at.is_(None))
            .first()
        )
        if not existing_job:
            return None  # Or raise an exception

        # Convert model to dict and filter out None values
        update_data = {k: v for k, v in job.dict().items() if v is not None}

        # Apply the updates
        for key, value in update_data.items():
            setattr(existing_job, key, value)

        # Commit and refresh
        self.session.commit()
        self.session.refresh(existing_job)

        # Convert DB model to domain model
        return self._to_domain_model(existing_job)

    def soft_delete_job(self, job_id: str) -> None:
        """
        Delete a job by setting deleted_at along with its related drawings (soft delete).

        Args:
            job_id: ID of the job to delete

        Raises:
            ValueError: If job has relationships that prevent soft deletion
            Exception: If job not found or other database error occurs
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # First, find all related drawings that are not deleted
            drawings = (
                self.session.query(Drawing)
                .filter(Drawing.job_id == job_id, Drawing.deleted_at.is_(None))
                .all()
            )

            # Soft delete the related drawings
            for drawing in drawings:
                drawing.deleted_at = datetime.now()

            # Find the job
            job = (
                self.session.query(Job)
                .filter(Job.id == job_id, Job.deleted_at.is_(None))
                .first()
            )

            if not job:
                raise ValueError(f"Job with ID {job_id} not found")

            # Soft delete the job
            job.deleted_at = datetime.now()

            # Commit the changes
            self.session.commit()

        except Exception as e:
            # Rollback on exception
            self.session.rollback()
            logger.error(f"Error soft deleting job: {str(e)}", exc_info=True)

            # Check for constraint violations
            error_msg = str(e).lower()
            if "integrity" in error_msg or "foreign key" in error_msg or "constraint" in error_msg:
                raise ValueError("Cannot soft delete job: Foreign key constraint violation. This job has related records that prevent deletion.")
            else:
                # Re-raise all other exceptions
                raise

    def delete_job(self, job_id: str) -> None:
        """
        Delete a job from the database (completely remove).

        Args:
            job_id: ID of the job to delete

        Raises:
            ValueError: If job has relationships that prevent deletion
            Exception: If job not found or other database error occurs
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # First check if the job exists
            job = (
                self.session.query(Job)
                .filter(Job.id == job_id, Job.deleted_at.isnot(None))
                .first()
            )

            if not job:
                raise ValueError(f"Job with ID {job_id} not found")

            # First, delete all related drawings
            self.session.query(Drawing).filter(Drawing.job_id == job_id).delete()

            # Then delete the job
            self.session.delete(job)

            # Commit the changes
            self.session.commit()

        except Exception as e:
            # Rollback on exception
            self.session.rollback()
            logger.error(f"Error deleting job: {str(e)}", exc_info=True)

            # Check for constraint violations
            error_msg = str(e).lower()
            if "integrity" in error_msg or "foreign key" in error_msg or "constraint" in error_msg:
                raise ValueError("Cannot delete job: Foreign key constraint violation. This job has related records in other tables that need to be deleted first.")
            else:
                # Re-raise all other exceptions
                raise

    def update_job_status(self, job_id: str, status: JobStatus) -> None:
        """
        Update a job's status.

        Args:
            job_id: ID of the job to update
            status: New status

        Raises:
            Exception: If job not found
        """
        job = self.session.query(Job).filter(Job.id == job_id).first()
        if job:
            job.status = status
            self.session.commit()
        else:
            raise Exception("Job not found")

    def _to_domain_model(self, job: Job) -> DomainJobResponseModel:
        """
        Convert DB model to domain model.

        Args:
            job: Job DB model

        Returns:
            Domain model representation of job
        """
        return DomainJobResponseModel(
            id=job.id,
            name=job.name,
            status=job.status,
            year_built=job.year_built,
            description=job.description,
            summary=job.summary,
            jvm_client_code=job.jvm_client_code,
            client_name=job.client_name,
            job_code=job.job_code,
            created_at=job.created_at,
            updated_at=job.updated_at,
            deleted_at=job.deleted_at,
            generations=None,  # Will be set separately if available
        )

    def _generation_to_domain_model(self, generation: Generation) -> DomainGenerationResponseModel:
        """
        Convert Generation DB model to domain model.

        Args:
            generation: Generation DB model

        Returns:
            Domain model representation of generation
        """
        # BatchStatus is a string enum, so we can convert it directly to string
        # Handle potential None values (though they should have defaults)
        def get_batch_status(status):
            if status is None:
                return None
            # BatchStatus is a string enum, so str() will get the value
            return str(status)

        return DomainGenerationResponseModel(
            id=generation.id,
            job_id=generation.job_id,
            launched_at=generation.launched_at,
            batch_1_status=get_batch_status(generation.batch_1_status),
            batch_1_updated_at=generation.batch_1_updated_at,
            batch_2_status=get_batch_status(generation.batch_2_status),
            batch_2_updated_at=generation.batch_2_updated_at,
            batch_3_status=get_batch_status(generation.batch_3_status),
            batch_3_updated_at=generation.batch_3_updated_at,
            batch_4_status=get_batch_status(generation.batch_4_status),
            batch_4_updated_at=generation.batch_4_updated_at,
            batch_5_status=get_batch_status(generation.batch_5_status),
            batch_5_updated_at=generation.batch_5_updated_at,
            created_at=generation.created_at,
            updated_at=generation.updated_at,
            deleted_at=generation.deleted_at,
        )

    def add_user_to_job(self, job_id: str, user_id: str, user_type: JobUserType) -> None:
        """
        Add a user to a job with specific type.

        Args:
            job_id: Job ID
            user_id: User ID
            user_type: Job-User relation type (PJC/JOB_PJC/STAFF)

        Raises:
            ValueError: If job or user not found, or if relation already exists
        """
        # Check if job exists
        job = self.session.query(Job).filter(
            Job.id == job_id,
            Job.deleted_at.is_(None)
        ).first()
        if not job:
            raise ValueError(f"Job with ID {job_id} not found")

        # Check if user exists
        from app.db.models.user import User
        user = self.session.query(User).filter(
            User.id == user_id,
            User.deleted_at.is_(None)
        ).first()
        if not user:
            raise ValueError(f"User with ID {user_id} not found")

        # Check if relation already exists
        existing = self.session.query(JobUser).filter(
            JobUser.job_id == job_id,
            JobUser.user_id == user_id
        ).first()
        if existing:
            raise ValueError(f"User {user_id} is already assigned to job {job_id}")

        # Create new relation
        job_user = JobUser(
            job_id=job_id,
            user_id=user_id,
            type=user_type
        )
        self.session.add(job_user)
        self.session.commit()
        self.session.refresh(job_user)

    def remove_user_from_job(self, job_id: str, user_id: str) -> None:
        """
        Remove a user from a job.

        Args:
            job_id: Job ID
            user_id: User ID

        Raises:
            ValueError: If relation not found
        """
        job_user = self.session.query(JobUser).filter(
            JobUser.job_id == job_id,
            JobUser.user_id == user_id
        ).first()

        if not job_user:
            raise ValueError(f"User {user_id} is not assigned to job {job_id}")

        self.session.delete(job_user)
        self.session.commit()

    def get_job_users(self, job_id: str) -> List[DomainJobUserModel]:
        """
        Get all users associated with a job.

        Args:
            job_id: Job ID

        Returns:
            List of job-user relations with type
        """
        job_users = self.session.query(JobUser).filter(
            JobUser.job_id == job_id
        ).all()

        return [
            DomainJobUserModel(
                id=ju.id,
                job_id=ju.job_id,
                user_id=ju.user_id,
                type=ju.type
            )
            for ju in job_users
        ]

    def update_job_user_type(self, job_id: str, user_id: str, user_type: JobUserType) -> None:
        """
        Update the type of a user in a job.

        Args:
            job_id: Job ID
            user_id: User ID
            user_type: New job-user relation type

        Raises:
            ValueError: If relation not found
        """
        job_user = self.session.query(JobUser).filter(
            JobUser.job_id == job_id,
            JobUser.user_id == user_id
        ).first()

        if not job_user:
            raise ValueError(f"User {user_id} is not assigned to job {job_id}")

        job_user.type = user_type
        self.session.commit()
        self.session.refresh(job_user)

    def get_user_job_relation_type(self, job_id: str, user_id: str) -> Optional[JobUserType]:
        """
        Get the relation type of a user for a specific job.

        Args:
            job_id: Job ID
            user_id: User ID

        Returns:
            JobUserType if relation exists, None otherwise
        """
        job_user = self.session.query(JobUser).filter(
            JobUser.job_id == job_id,
            JobUser.user_id == user_id
        ).first()

        if job_user:
            return job_user.type
        return None

    def add_building_to_job(self, job_id: str, building_id: str) -> None:
        """
        Add a building to a job.

        Args:
            job_id: Job ID
            building_id: Building ID

        Raises:
            ValueError: If job or building not found, or if relation already exists
        """
        # Check if job exists
        job = self.session.query(Job).filter(
            Job.id == job_id,
            Job.deleted_at.is_(None)
        ).first()
        if not job:
            raise ValueError(f"Job with ID {job_id} not found")

        # Check if building exists
        from app.db.models.building import Building
        building = self.session.query(Building).filter(
            Building.id == building_id,
            Building.deleted_at.is_(None)
        ).first()
        if not building:
            raise ValueError(f"Building with ID {building_id} not found")

        # Check if relation already exists
        existing = self.session.query(BuildingJob).filter(
            BuildingJob.building_id == building_id,
            BuildingJob.job_id == job_id
        ).first()
        if existing:
            raise ValueError(f"Building {building_id} is already assigned to job {job_id}")

        # Create new relation
        building_job = BuildingJob(
            building_id=building_id,
            job_id=job_id
        )
        self.session.add(building_job)
        self.session.commit()
        self.session.refresh(building_job)

    def remove_building_from_job(self, job_id: str, building_id: str) -> None:
        """
        Remove a building from a job.

        Args:
            job_id: Job ID
            building_id: Building ID

        Raises:
            ValueError: If relation not found
        """
        building_job = self.session.query(BuildingJob).filter(
            BuildingJob.building_id == building_id,
            BuildingJob.job_id == job_id
        ).first()

        if not building_job:
            raise ValueError(f"Building {building_id} is not assigned to job {job_id}")

        self.session.delete(building_job)
        self.session.commit()

    def get_job_buildings(self, job_id: str) -> List[str]:
        """
        Get all building IDs associated with a job.

        Args:
            job_id: Job ID

        Returns:
            List of building IDs
        """
        building_jobs = self.session.query(BuildingJob).filter(
            BuildingJob.job_id == job_id
        ).all()

        return [bj.building_id for bj in building_jobs]

    def assign_pjc_with_role_update(self, job_id: str, new_pjc_user_id: str) -> None:
        """
        Assign a new PJC user to a job with role management.

        Business logic:
        1. Find all current PJC users for this job
        2. For each current PJC user:
           - Demote User.role from MANAGER to EDITOR
           - Remove job-user relation
        3. For the new PJC user:
           - Promote User.role to MANAGER
           - Create PJC relation to the job

        Args:
            job_id: Job ID
            new_pjc_user_id: ID of the new PJC user

        Raises:
            ValueError: If job or user not found, or if user is deleted
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # 1. Verify job exists and is not deleted
            job = self.session.query(Job).filter(
                Job.id == job_id,
                Job.deleted_at.is_(None)
            ).first()
            if not job:
                raise ValueError(f"Job with ID {job_id} not found or is deleted")

            # 2. Verify new PJC user exists and is not deleted
            from app.db.models.user import User
            new_pjc_user = self.session.query(User).filter(
                User.id == new_pjc_user_id,
                User.deleted_at.is_(None)
            ).first()
            if not new_pjc_user:
                raise ValueError(f"User with ID {new_pjc_user_id} not found or is deleted")

            # 3. Get all current PJC users for this job
            current_pjc_relations = self.session.query(JobUser).filter(
                JobUser.job_id == job_id,
                JobUser.type == JobUserType.PJC
            ).all()

            logger.info(f"Found {len(current_pjc_relations)} current PJC users for job {job_id}")

            # 4. Check if the new PJC user is already the only current PJC user
            if (len(current_pjc_relations) == 1 and
                current_pjc_relations[0].user_id == new_pjc_user_id):
                logger.info(f"User {new_pjc_user_id} is already the PJC for job {job_id}, no changes needed")
                return

            # 5. For each current PJC user: demote role and remove relation
            for relation in current_pjc_relations:
                user = self.session.query(User).filter(
                    User.id == relation.user_id,
                    User.deleted_at.is_(None)
                ).first()

                if user:
                    # Only demote if user is currently a MANAGER
                    if user.role == UserRole.MANAGER:
                        logger.info(f"Demoting user {user.id} from MANAGER to EDITOR")
                        user.role = UserRole.EDITOR
                        user.updated_at = datetime.now()
                    else:
                        logger.info(f"User {user.id} is not a MANAGER (current role: {user.role}), skipping demotion")

                # Remove the job-user relation
                logger.info(f"Removing PJC relation for user {relation.user_id} from job {job_id}")
                self.session.delete(relation)

            # 5. Promote new PJC user to MANAGER
            logger.info(f"Promoting user {new_pjc_user_id} to MANAGER")
            new_pjc_user.role = UserRole.MANAGER
            new_pjc_user.updated_at = datetime.now()

            # 6. Create new PJC relation (or update if already exists)
            existing_relation = self.session.query(JobUser).filter(
                JobUser.job_id == job_id,
                JobUser.user_id == new_pjc_user_id
            ).first()

            if existing_relation:
                # Update existing relation to PJC type
                logger.info(f"Updating existing relation for user {new_pjc_user_id} to PJC type")
                existing_relation.type = JobUserType.PJC
            else:
                # Create new PJC relation
                logger.info(f"Creating new PJC relation for user {new_pjc_user_id} to job {job_id}")
                new_relation = JobUser(
                    job_id=job_id,
                    user_id=new_pjc_user_id,
                    type=JobUserType.PJC
                )
                self.session.add(new_relation)

            # 7. Commit all changes
            self.session.commit()
            logger.info(f"Successfully assigned PJC user {new_pjc_user_id} to job {job_id}")

        except Exception as e:
            self.session.rollback()
            logger.error(f"Error assigning PJC with role update: {e}", exc_info=True)
            raise

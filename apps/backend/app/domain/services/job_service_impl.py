"""Job service implementation in the domain layer."""

import logging
import os
import subprocess
import sys
from typing import List, Optional, Tuple

from fastapi import status
from fastapi.responses import JSONResponse

from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.lambda_reponse import LambdaResponse
from app.domain.interfaces.building.building_repository_interface import (
    BuildingRepositoryInterface,
)
from app.domain.interfaces.job_repository_interface import (
    JobRepositoryInterface,
)
from app.domain.interfaces.job_service_interface import (
    DomainJobServiceInterface,
)
from app.domain.models.building_models import DomainBuildingSimpleResponseModel
from app.domain.models.job_models import (
    DomainJobCreateModel,
    DomainJobExpandResponseModel,
    DomainJobResponseModel,
    DomainJobUpdateModel,
)
from app.shared.types.enums import JobStatus

logger = logging.getLogger(__name__)


class DomainJobServiceImpl(DomainJobServiceInterface):
    """Implementation of the job service in the domain layer."""

    def __init__(
        self,
        job_repository: JobRepositoryInterface,
        building_repository: Optional[BuildingRepositoryInterface] = None,
    ):
        """
        Initialize with repositories.

        Args:
            job_repository: Required job repository implementation
            building_repository: Optional building repository; if None, automatically generated from same Session
        """
        if job_repository is None:
            raise ValueError("job_repository is required")

        # Get existing session (session attribute if BaseMySqlRepository, otherwise _db)
        session = getattr(job_repository, "session", getattr(job_repository, "_db", None))

        if building_repository is None:
            from app.infrastructure.repositories.building_repository_impl import (
                BuildingRepositoryImpl,
            )
            if session is None:
                raise ValueError("building_repository is required when session is unavailable")
            building_repository = BuildingRepositoryImpl(session)

        self.job_repository = job_repository
        self.building_repository = building_repository

        # Keep a reference to session for reuse in methods
        if hasattr(self.job_repository, "session"):
            self.session = self.job_repository.session

    def get_job(self, job_id: str) -> Optional[DomainJobExpandResponseModel]:
        """
        Get a job by ID with expanded data.

        Args:
            job_id: ID of the job to retrieve

        Returns:
            DomainJobExpandResponseModel with expanded data or None if not found

        Raises:
            Exception: If job not found
        """
        try:
            job = self.job_repository.get_job(job_id)
            if not job:
                return None

            buildings = self.building_repository.get_buildings_by_job_id(job.id)

            return DomainJobExpandResponseModel(
                id=job.id,
                name=job.name,
                status=job.status,
                description=job.description,
                summary=job.summary,
                year_built=job.year_built,
                buildings=[DomainBuildingSimpleResponseModel(id=building.id, name=building.name) for building in buildings],
                created_at=job.created_at,
                updated_at=job.updated_at,
                deleted_at=job.deleted_at,
            )
        except Exception as e:
            # Log the error
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error retrieving job: {e}", exc_info=True)
            raise


    def get_jobs(
        self, page: int = 1, countPerPage: int = 10
    ) -> List[DomainJobResponseModel]:
        """
        Get jobs with pagination parameters.

        Args:
            page: Page number, starting from 1
            countPerPage: Number of items per page

        Returns:
            List of domain models
        """
        offset = (page - 1) * countPerPage
        return self.job_repository.get_jobs(limit=countPerPage, offset=offset)

    def get_jobs_count(self) -> int:
        """
        Get total count of non-deleted jobs.

        Returns:
            Total count
        """
        return self.job_repository.get_jobs_count()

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
            page: Page number, starting from 1
            count_per_page: Number of items per page
            search: Search term for filtering by name
            deleted: Whether to include soft-deleted jobs

        Returns:
            Tuple of (jobs list, total count)
        """
        return self.job_repository.get_jobs_paginated(
            page=page,
            count_per_page=count_per_page,
            search=search,
            searchType=searchType,
            sortBy=sortBy,
            deleted=deleted,
            user_id=user_id,
            user_role=user_role
        )

    def create_job(
        self, job: DomainJobCreateModel, user_id: str
    ) -> DomainJobResponseModel:
        """
        Create a new job.

        Args:
            job: Domain model with job creation data

        Returns:
            Created job
        """
        return self.job_repository.create_job(job, user_id)

    def update_job(
        self, job_id: str, job: DomainJobUpdateModel
    ) -> Optional[DomainJobResponseModel]:
        """
        Update an existing job.

        Args:
            job_id: ID of the job to update
            job: Domain model with job update data

        Returns:
            Updated job or None if job not found
        """
        # Verify job exists
        existing = self.job_repository.get_job(job_id)
        if not existing:
            return None

        # Update job
        return self.job_repository.update_job(job_id, job)

    def soft_delete_job(self, job_id: str) -> bool:
        """
        Soft delete a job.

        Args:
            job_id: ID of the job to soft delete

        Returns:
            True if successful, False if job not found

        Raises:
            ValueError: If job has relationships that prevent deletion
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Verify job exists
            existing = self.job_repository.get_job(job_id)
            if not existing:
                return False

            self.job_repository.soft_delete_job(job_id)
            return True
        except Exception as e:
            error_msg = str(e).lower()
            logger.error(f"Error soft deleting job: {e}", exc_info=True)

            # Check if error is due to integrity constraint or key constraints
            if any(term in error_msg for term in ['integrity', 'foreign key', 'constraint', 'cannot delete', 'associated', 'related']):
                raise ValueError(f"Job has related records that prevent deletion: {str(e)}")
            # Re-raise all other exceptions
            raise

    def delete_job(self, job_id: str) -> bool:
        """
        Delete a job (hard delete - completely remove from database).

        This completely removes the record from the database.

        Args:
            job_id: ID of the job to hard delete

        Returns:
            True if successful, False if job not found

        Raises:
            ValueError: If job has relationships that prevent deletion
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Don't check for existence here since get_project filters out soft-deleted jobs
            # The repository's delete_project method will handle the "not found" case properly
            self.job_repository.delete_job(job_id)
            return True
        except ValueError as e:
            # Check if this is a "not found" error from the repository
            if "not found" in str(e).lower():
                return False
            # Check if error is due to integrity constraint or key constraints
            error_msg = str(e).lower()
            if any(term in error_msg for term in ['integrity', 'foreign key', 'constraint', 'cannot delete', 'associated', 'related']):
                raise ValueError("Job has related records (equipments, drawings, etc.) that prevent deletion. Please delete these records first.")
            # Re-raise all other ValueError exceptions
            raise
        except Exception as e:
            error_msg = str(e).lower()
            logger.error(f"Error deleting job: {e}", exc_info=True)

            # Check if error is due to integrity constraint or key constraints
            if any(term in error_msg for term in ['integrity', 'foreign key', 'constraint', 'cannot delete', 'associated', 'related']):
                raise ValueError("Job has related records (equipments, drawings, etc.) that prevent deletion. Please delete these records first.")
            # Re-raise all other exceptions
            raise

    def update_job_status(self, job_id: str, status: JobStatus) -> bool:
        """
        Update a job's status.

        Args:
            job_id: ID of the job to update
            status: New status

        Returns:
            True if successful, False if job not found
        """
        try:
            # Verify job exists
            existing = self.job_repository.get_job(job_id)
            if not existing:
                return False

            self.job_repository.update_job_status(job_id, status)
            return True
        except Exception as e:
            # Log the error
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error updating job status: {e}", exc_info=True)
            return False

    def get_job_detailed(self, job_id: str):
        """
        Get a job by ID with detailed information including counts and lists of related entities.

        Args:
            job_id: ID of the job to retrieve

        Returns:
            Tuple of (DomainJobExpandResponseModel, dict with detailed data) or None if not found
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Get the basic job first
            job = self.job_repository.get_job(job_id)
            if not job:
                return None

            # Get database session for additional queries
            if hasattr(self, 'session'):
                db = self.session
            else:
                raise ValueError("Database session is required but not provided")

            from app.db.models.drawing import Drawing
            from app.db.models.equipment import Equipment
            from app.db.models.floor import Floor
            from app.db.models.room import Room
            from app.db.models.table_figure import TableFigure

            # Count related entities
            count_drawings = db.query(Drawing).filter(
                Drawing.job_id == job_id,
                Drawing.deleted_at.is_(None)
            ).count()

            count_table_figures = db.query(TableFigure).filter(
                TableFigure.job_id == job_id,
                TableFigure.deleted_at.is_(None)
            ).count()

            count_floors = db.query(Floor).filter(
                Floor.job_id == job_id,
                Floor.deleted_at.is_(None)
            ).count()

            count_rooms = db.query(Room).filter(
                Room.job_id == job_id,
                Room.deleted_at.is_(None)
            ).count()

            count_equipments = db.query(Equipment).filter(
                Equipment.job_id == job_id,
                Equipment.deleted_at.is_(None)
            ).count()

            # Fetch first 10 of each entity type
            drawings = db.query(Drawing).filter(
                Drawing.job_id == job_id,
                Drawing.deleted_at.is_(None)
            ).limit(10).all()

            table_figures = db.query(TableFigure).filter(
                TableFigure.job_id == job_id,
                TableFigure.deleted_at.is_(None)
            ).limit(10).all()

            floors = db.query(Floor).filter(
                Floor.job_id == job_id,
                Floor.deleted_at.is_(None)
            ).limit(10).all()

            rooms = db.query(Room).filter(
                Room.job_id == job_id,
                Room.deleted_at.is_(None)
            ).limit(10).all()

            equipments = db.query(Equipment).filter(
                Equipment.job_id == job_id,
                Equipment.deleted_at.is_(None)
            ).limit(10).all()

            buildings = self.building_repository.get_buildings_by_job_id(job.id)

            # Get users by type
            from app.db.models.associations import JobUser
            from app.db.models.user import User
            from app.shared.types.enums import JobUserType

            pjc_users = db.query(User).join(JobUser).filter(
                JobUser.job_id == job_id,
                JobUser.type == JobUserType.PJC,
                User.deleted_at.is_(None)
            ).all()

            job_pjc_users = db.query(User).join(JobUser).filter(
                JobUser.job_id == job_id,
                JobUser.type == JobUserType.JOB_PJC,
                User.deleted_at.is_(None)
            ).all()

            staff_users = db.query(User).join(JobUser).filter(
                JobUser.job_id == job_id,
                JobUser.type == JobUserType.STAFF,
                User.deleted_at.is_(None)
            ).all()

            # Create expanded model with basic data
            expanded_project = DomainJobExpandResponseModel(
                id=job.id,
                name=job.name,
                job_code=job.job_code,
                jvm_client_code=job.jvm_client_code,
                client_name=job.client_name,
                status=job.status,
                description=job.description,
                summary=job.summary,
                year_built=job.year_built,
                buildings=[DomainBuildingSimpleResponseModel(id=building.id, name=building.name) for building in buildings],
                created_at=job.created_at,
                updated_at=job.updated_at,
                deleted_at=job.deleted_at,
            )

            # Create detailed data dict
            detailed_data = {
                'count_drawings': count_drawings,
                'count_table_figures': count_table_figures,
                'count_floors': count_floors,
                'count_rooms': count_rooms,
                'count_elements': count_equipments,
                'drawings_list': drawings,
                'table_figures_list': table_figures,
                'floors_list': floors,
                'rooms_list': rooms,
                'elements_list': equipments,
                'pjc_users': pjc_users,
                'job_pjc_users': job_pjc_users,
                'staff_users': staff_users,
            }

            return (expanded_project, detailed_data)

        except Exception as e:
            logger.error(f"Error retrieving detailed job: {e}", exc_info=True)
            raise

    def analyze_drawing(self, job_id: str) -> DomainJobResponseModel:
        """
        Analyze a drawing (job).

        Args:
            job_id: ID of the drawing/job to analyze

        Returns:
            Analysis result domain model

        Raises:
            ValueError: If job not found
        """
        # Retrieve the job using the appropriate repository
        job = self.job_repository.get_by_id(job_id)
        if not job:
            raise ValueError(f"Job with ID {job_id} not found")

        # Placeholder analysis result
        return DomainJobResponseModel(
            id=job.id,
            name=job.name,
            file_id=job.file_id,
            analysis_result="Analysis not yet implemented",
        )

    def launch_analysis(
        self,
        job_id: str,
        generation_id: str,
        job_type: str,
        operation: str
    ) -> LambdaResponse:
        import logging
        logger = logging.getLogger(__name__)
        """
        Launch analysis for a job by running batch jobs.

        Args:
            job_id: The ID of the job to analyze
            job_type: The type of analysis job to run
            operation: The operation to perform (upload or migrate)

        Returns:
            LambdaResponse with job execution status and output
        """
        # Get the batch script path
        script_path = os.path.join(os.path.dirname(__file__), "../../api/v1/batch/job.py")
        if not os.path.exists(script_path):
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=ErrorResponseDto(
                    code="BATCH_ERROR",
                    messages=[MessageDto(message="Batch script not found")]
                ).dict(),
            )

        logger.info(f"Launching analysis for job {job_id}: type={job_type}, operation={operation}")

        # Run the batch script with job_id
        result = subprocess.run(
            [sys.executable, script_path, job_type, operation, job_id, generation_id],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            logger.error(f"Analysis failed for job {job_id}: {result.stderr}")
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=ErrorResponseDto(
                    code="ANALYSIS_ERROR",
                    messages=[MessageDto(
                        message=f"Analysis failed: {result.stderr}"
                    )]
                ).dict(),
            )

        return LambdaResponse(
            status="success",
            message=f"Analysis completed successfully for job {job_id}",
            output=result.stdout.strip()
        )

    def get_job_summary_data(self, job_id: str) -> Optional[dict]:
        """
        Get job summary data including entity counts by drawing type.

        Args:
            job_id: The ID of the job to get summary data for

        Returns:
            Dictionary with summary data including entity counts by drawing type
        """
        try:
            # Check if job exists
            job = self.job_repository.get_job(job_id)
            if not job:
                return None

            # Import models at top level to avoid circular imports
            from sqlalchemy import func

            from app.db.models.drawing import Drawing
            from app.db.models.equipment import Equipment
            from app.db.models.file import File
            from app.db.models.floor import Floor
            from app.db.models.room import Room
            from app.db.models.table_figure import TableFigure

            # Get database session
            db = self.session

            # Get source files based on drawings for this job (files table has no job_id)
            # Prefer drawing.file if available, otherwise look up File by uploaded_file_id
            drawing_files = db.query(
                Drawing.file,
                Drawing.uploaded_drawing_type,
                Drawing.uploaded_file_id,
            ).filter(
                Drawing.job_id == job_id,
                Drawing.deleted_at.is_(None)
            ).distinct().all()

            # Bulk fetch missing file names by uploaded_file_id
            file_ids_to_fetch = [row[2] for row in drawing_files if not row[0] and row[2]]
            files_map = {}
            if file_ids_to_fetch:
                files = db.query(File.id, File.file_name, File.type).filter(
                    File.id.in_(file_ids_to_fetch),
                    File.deleted_at.is_(None)
                ).all()
                files_map = {f.id: (f.file_name, f.type) for f in files}

            source_files: list[str] = []
            source_files_by_type: dict[str, list[str]] = {}

            for file_name, drawing_type, uploaded_file_id in drawing_files:
                # Resolve file name fallback
                resolved_name = file_name
                resolved_type = None
                if not resolved_name and uploaded_file_id in files_map:
                    resolved_name, resolved_type = files_map[uploaded_file_id]

                # Normalize drawing type (prefer drawing_type; fallback to file.type)
                if drawing_type is not None:
                    # Enum value -> convert to lowercase string
                    normalized_type = str(getattr(drawing_type, 'value', drawing_type)).lower()
                elif resolved_type:
                    normalized_type = str(resolved_type).lower()
                else:
                    normalized_type = 'other'

                if normalized_type not in ['design', 'structure', 'electrical', 'mechanical']:
                    normalized_type = 'other'

                # Use placeholder if still no name
                if not resolved_name:
                    resolved_name = "unknown"

                source_files.append(resolved_name)
                source_files_by_type.setdefault(normalized_type, []).append(resolved_name)

            # Get buildings associated with this job
            buildings_data = self.building_repository.get_buildings_by_job_id(job_id)
            buildings = [building.name for building in buildings_data]
            logger.info(f"Buildings found for job {job_id}: {buildings}")

            # Helper function to get entity counts by drawing type
            def get_entity_counts_by_drawing_type(entity_model):
                # Import enum here to avoid circular imports
                from app.shared.types.enums import DrawingTypeEnum

                # First, get total count to verify data exists
                total_count = db.query(func.count(entity_model.id)).filter(
                    entity_model.job_id == job_id,
                    entity_model.deleted_at.is_(None)
                ).scalar()

                logger.info(f"Total {entity_model.__tablename__} count for job {job_id}: {total_count}")

                # Get distinct uploaded_drawing_type values to debug
                distinct_types = db.query(entity_model.uploaded_drawing_type).filter(
                    entity_model.job_id == job_id,
                    entity_model.deleted_at.is_(None)
                ).distinct().all()

                logger.info(f"Distinct uploaded_drawing_type values for {entity_model.__tablename__}: {[t[0] for t in distinct_types]}")

                counts_query = db.query(
                    entity_model.uploaded_drawing_type,
                    func.count(entity_model.id).label('count')
                ).filter(
                    entity_model.job_id == job_id,
                    entity_model.deleted_at.is_(None)
                ).group_by(entity_model.uploaded_drawing_type)

                counts = {}
                query_results = counts_query.all()
                logger.info(f"Query results for {entity_model.__tablename__}: {[(row[0], row[1]) for row in query_results]}")

                for row in query_results:
                    drawing_type = row[0]  # This will be the enum value
                    count = row[1]

                    # Handle enum values properly
                    if drawing_type is None:
                        counts['other'] = counts.get('other', 0) + count
                    elif drawing_type == DrawingTypeEnum.design:
                        counts['design'] = counts.get('design', 0) + count
                    elif drawing_type == DrawingTypeEnum.structure:
                        counts['structure'] = counts.get('structure', 0) + count
                    elif drawing_type == DrawingTypeEnum.electrical:
                        counts['electrical'] = counts.get('electrical', 0) + count
                    elif drawing_type == DrawingTypeEnum.mechanical:
                        counts['mechanical'] = counts.get('mechanical', 0) + count
                    elif drawing_type == DrawingTypeEnum.other:
                        counts['other'] = counts.get('other', 0) + count
                    else:
                        # Handle any legacy string values by converting to lowercase
                        if hasattr(drawing_type, 'value'):
                            # If it's an enum, get its value
                            drawing_type_str = drawing_type.value.lower()
                        else:
                            # If it's a string, use it directly
                            drawing_type_str = str(drawing_type).lower()

                        if drawing_type_str in ['design', 'structure', 'electrical', 'mechanical']:
                            counts[drawing_type_str] = counts.get(drawing_type_str, 0) + count
                        elif drawing_type_str in ['Design', 'Design Drawing']:
                            counts['design'] = counts.get('design', 0) + count
                        elif drawing_type_str in ['Structure', 'Structural']:
                            counts['structure'] = counts.get('structure', 0) + count
                        elif drawing_type_str in ['Electrical', 'Electrical Equipment']:
                            counts['electrical'] = counts.get('electrical', 0) + count
                        elif drawing_type_str in ['Mechanical', 'Mechanical Equipment']:
                            counts['mechanical'] = counts.get('mechanical', 0) + count
                        else:
                            counts['other'] = counts.get('other', 0) + count

                # Ensure all keys are present
                for key in ['design', 'structure', 'electrical', 'mechanical', 'other']:
                    if key not in counts:
                        counts[key] = 0

                logger.info(f"Final counts for {entity_model.__tablename__}: {counts}")
                return counts

            # Get entity counts by drawing type
            drawings_counts = get_entity_counts_by_drawing_type(Drawing)
            table_figures_counts = get_entity_counts_by_drawing_type(TableFigure)
            floors_counts = get_entity_counts_by_drawing_type(Floor)
            rooms_counts = get_entity_counts_by_drawing_type(Room)
            equipments_counts = get_entity_counts_by_drawing_type(Equipment)

            return {
                'source_files': source_files,
                'source_files_by_type': source_files_by_type,
                'buildings': buildings,
                'drawings': drawings_counts,
                'table_figures': table_figures_counts,
                'floors': floors_counts,
                'rooms': rooms_counts,
                'equipments': equipments_counts
            }

        except Exception as e:
            logger.error(f"Error getting job summary data for job {job_id}: {str(e)}")
            return None


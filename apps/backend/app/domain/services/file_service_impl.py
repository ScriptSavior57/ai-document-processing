"""File service implementation in the domain layer."""

import logging
import uuid
from datetime import datetime
from typing import List, Optional, Tuple

from app.core.config import get_config

# from app.domain.interfaces.file.file_repository_interface import (
#     # FileRepositoryInterface,
# )
from app.domain.interfaces.file_service_interface import DomainFileServiceInterface
from app.domain.models.file_models import (
    DomainFileMetadataModel,
    DomainFileResponseModel,
    DomainFileSaveModel,
    DomainFileUpdateModel,
)
from app.infrastructure.external.step_function_client import StepFunctionClient
from app.infrastructure.repositories.building_job_relation_repository_impl import (
    BuildingJobRelationRepositoryImpl,
)
from app.infrastructure.repositories.file_repository_impl import (
    FileRepositoryImpl,
)
from app.infrastructure.repositories.generation_repository_impl import (
    GenerationRepositoryImpl,
)
from app.infrastructure.repositories.job_repository_impl import (
    JobRepositoryImpl,
)
from app.infrastructure.storage.aws_s3_storage_impl import AWSS3StorageImpl

logger = logging.getLogger(__name__)


class DomainFileServiceImpl(DomainFileServiceInterface):
    """Implementation of the file service in the domain layer."""

    def __init__(
        self,
        file_repository: FileRepositoryImpl,
        s3_storage_impl: Optional[AWSS3StorageImpl] = None,
        job_repository_impl: Optional[JobRepositoryImpl] = None,
        building_job_relation_repository_impl: Optional[BuildingJobRelationRepositoryImpl] = None,
        generation_repository_impl: Optional[GenerationRepositoryImpl] = None,
        step_function_client: Optional[StepFunctionClient] = None
    ):
        self._repository = file_repository

        if s3_storage_impl is None:
            self._s3_storage_impl = AWSS3StorageImpl()
        else:
            self._s3_storage_impl = s3_storage_impl

        if job_repository_impl is None:
            # Safely create using the SAME session as file_repository (no new connection)
            session = getattr(file_repository, '_db', None)
            if session is None:
                raise ValueError("job_repository_impl is required when db_session is not provided")
            self._job_repository_impl = JobRepositoryImpl(session)
        else:
            self._job_repository_impl = job_repository_impl

        if building_job_relation_repository_impl is None:
            session = getattr(file_repository, '_db', None)
            if session is None:
                raise ValueError("building_job_relation_repository_impl is required when db_session is not provided")
            self._building_job_relation_repository_impl = BuildingJobRelationRepositoryImpl(session)
        else:
            self._building_job_relation_repository_impl = building_job_relation_repository_impl

        # Generation repository requires database session, so we store the reference
        # It will be injected from the application layer
        self._generation_repository_impl = generation_repository_impl

        if step_function_client is None:
            self._step_function_client = StepFunctionClient()
        else:
            self._step_function_client = step_function_client

    def get_file(self, id: str) -> DomainFileResponseModel:
        return self._repository.get_file(id)

    def get_files(
        self, building_id: str, limit: int, offset: int, search: str = None, deleted: bool = False
    ) -> Tuple[List[DomainFileResponseModel], int]:
        files, total_count = self._repository.get_files(building_id, limit, offset, search, deleted)

        if files is None:
            raise ValueError("Files not found")

        return files, total_count

    def save_file(self, file: DomainFileSaveModel) -> None:
        self._repository.save_file(file)

    def save_files(self, files: List[DomainFileSaveModel], building_id: str, job_id: Optional[str] = None) -> List[DomainFileResponseModel]:
        """
        Save files and update metadata using new S3 bucket structure.

        Args:
            files: List of files to save
            building_id: Building ID for the files
            job_id: Optional job ID to use for metadata.json generation. If provided, this job_id will be used instead of looking up from building relations.

        Returns:
            List of saved file response models
        """
        # Set building_id on all files before saving
        for file in files:
            file.building_id = building_id

        saved_files = self._repository.save_files(files)

        # If job_id provided, use it directly
        if job_id:
            logger.info(f"Using provided job_id: {job_id}")
            job = self._job_repository_impl.get_job(job_id)
            if job:
                job_name = job.name
            else:
                logger.warning(f"Job {job_id} not found, using default name")
                job_name = "Unknown Job"
        else:
            # Fallback: Get jobs associated with this building (legacy behavior)
            logger.info(f"No job_id provided, looking up from building {building_id}")
            jobs = self._building_job_relation_repository_impl.get_jobs(building_id)

            # Use the first job for S3 structure (for backward compatibility)
            # TODO: Consider building-based S3 structure in future
            if jobs and len(jobs) > 0:
                job_id = jobs[0].id
                job_name = jobs[0].name
            else:
                # Fallback if no job associated yet
                job_id = building_id
                job_name = "Unknown Job"

        # Get ALL files for this specific job from the database (not just current upload)
        # We need to query files by job_id, but files table doesn't have job_id directly
        # Files are linked to buildings, and buildings are linked to jobs via building_job_relation

        # For now, let's just use the current upload files to avoid the accumulation issue
        # TODO: Implement proper job-specific file querying when the relationship is clarified
        job_files = [DomainFileMetadataModel(
            id=file.id,
            name=file.file_name,
            path=file.file_path,
            content_type=file.content_type,
            type=file.type
        ) for file in files]  # Only current upload to prevent accumulation

        logger.info(f"📄 Creating metadata.json for job {job_id} with {len(job_files)} files (current upload only)")
        for file in job_files:
            logger.info(f"  - {file.name} (ID: {file.id}, Type: {file.type})")

        # Upload metadata.json with current upload files only (prevents accumulation)
        self._s3_storage_impl.upload_metadata_json(
            job_id=job_id,
            job_name=job_name,
            building_ids=[building_id],
            files=job_files,
            existing_metadata=None  # Don't use existing metadata to prevent accumulation
        )

        # Get or create generation for the job
        generation_id = None
        if self._generation_repository_impl is not None:
            try:
                generation = self._generation_repository_impl.get_generation_by_job_id(job_id)
                if generation is not None:
                    generation_id = generation.id
                    logger.info(f"Found existing generation {generation_id} for job {job_id}")
                else:
                    logger.info(f"No existing generation found for job {job_id}")
                    generation_id = None
            except Exception as e:
                logger.error(f"Failed to get/create generation for job {job_id}: {str(e)}")
                generation_id = None
        else:
            logger.warning(f"Generation repository not available. Skipping generation tracking for job {job_id}")

        # Trigger step function after successful file upload and metadata update
        # TODO: Enable step function after confirming in client requirements
        # self._trigger_step_function_after_upload(job_id, generation_id)
        logger.info(f"Step function trigger disabled. Would trigger for job {job_id} with generation {generation_id}")

        # Attach job_id to each file before returning
        for file in saved_files:
            file.job_id = job_id if job_id and job_id != building_id else None

        return saved_files

    def _trigger_step_function_after_upload(self, job_id: str, generation_id: Optional[str]) -> None:
        """
        Trigger step function after file upload completion.
        Currently disabled by default - enable by uncommenting the execution logic.

        Args:
            job_id: Job ID for the uploaded files
            generation_id: Generation ID for AI analysis tracking
        """
        try:
            # Get step function ARN from configuration
            config = get_config()
            state_machine_arn = config.aws.step_function_arn

            if not state_machine_arn:
                logger.info(f"Step function ARN not configured. Skipping trigger for job {job_id}")
                return

            if not generation_id:
                logger.warning(f"No generation_id available. Skipping step function trigger for job {job_id}")
                return

            # Prepare payload for step function with job_id and generation_id
            payload = {
                "job_id": job_id,
                "generation_id": generation_id,
                "trigger_type": "file_upload_complete",
                "timestamp": datetime.now().isoformat()
            }

            # Generate unique execution name
            execution_name = f"file-upload-{job_id}-{uuid.uuid4().hex[:8]}"

            # TRIGGER STEP FUNCTION - Currently disabled by if condition
            # Remove the 'if False:' condition to enable step function triggering
            if False:  # Disable step function trigger for now
                response = self._step_function_client.start_execution(
                    state_machine_arn=state_machine_arn,
                    input_data=payload,
                    execution_name=execution_name
                )
                logger.info(f"Step function triggered successfully for job {job_id}, generation {generation_id}. Execution ARN: {response.get('executionArn')}")
            else:
                logger.info(f"Step function trigger disabled. Would trigger for job {job_id} with generation {generation_id}")

        except Exception as e:
            # Log error but don't fail the file upload process
            logger.error(f"Failed to trigger step function for job {job_id}: {str(e)}")

    def update_file(self, id: str, file: DomainFileUpdateModel) -> DomainFileResponseModel:
        # Add console print to ensure visibility
        print(f"🔧 FILE UPDATE TRIGGERED: {id}")
        logger.warning(f"🔄 Updating metadata.json for job after file edit (ID: {id})")

        updated_file = self._repository.update_file(id, file)

        # Update metadata.json in S3 after file update
        try:
            print(f"🔄 UPDATING metadata.json for job {updated_file.job_id}")
            logger.warning(f"🔄 Updating metadata.json for job {updated_file.job_id} after file edit...")
            self._update_metadata_json_for_project(updated_file.job_id)
            print(f"✅ UPDATED metadata.json for job {updated_file.job_id}")
            logger.warning(f"✅ Updated metadata.json for job {updated_file.job_id} after file edit")
        except Exception as e:
            print(f"❌ FAILED to update metadata.json: {str(e)}")
            logger.error(f"❌ Failed to update metadata.json after file update for job {updated_file.job_id}: {str(e)}")

        return updated_file

    def delete_file(self, file_id: str) -> None:
        # Get file info before deletion for job_id
        file_info = self._repository.get_file(file_id)
        job_id = file_info.job_id

        print(f"🗑️ FILE DELETE TRIGGERED: {file_id}")
        logger.warning(f"🗑️ Deleting file {file_id} from job {job_id}")

        # Delete the file from database
        self._repository.delete_file(file_id)

        # Delete the file from S3 storage
        try:
            self._s3_storage_impl.delete_file(f"{job_id}/{file_info.file_path}")
        except Exception as e:
            logger.error(f"❌ Failed to delete file {file_info.file_path} from S3: {str(e)}")

        # Update metadata.json in S3 after file deletion
        try:
            print(f"🔄 UPDATING metadata.json for job {job_id} after deletion")
            logger.warning(f"🔄 Updating metadata.json for job {job_id} after file deletion...")
            self._update_metadata_json_for_project(job_id)
            print(f"✅ UPDATED metadata.json for job {job_id} after deletion")
            logger.warning(f"✅ Updated metadata.json for job {job_id} after file deletion")
        except Exception as e:
            print(f"❌ FAILED to update metadata.json after deletion: {str(e)}")
            logger.error(f"❌ Failed to update metadata.json after file deletion for job {job_id}: {str(e)}")

    def soft_delete_file(self, id: str) -> None:
        # Get file info before soft deletion for job_id
        file_info = self._repository.get_file(id)
        job_id = file_info.job_id

        # Soft delete the file in database
        self._repository.soft_delete_file(id)

        # Delete the file from S3 storage
        try:
            self._s3_storage_impl.delete_file(file_info.file_path)
        except Exception as e:
            logger.error(f"❌ Failed to delete file {file_info.file_path} from S3: {str(e)}")

        # Update metadata.json in S3 after soft deletion (removes from active files)
        try:
            logger.info(f"🔄 Updating metadata.json for job {job_id} after file soft deletion...")
            self._update_metadata_json_for_project(job_id)
            logger.info(f"✅ Updated metadata.json for job {job_id} after file soft deletion")
        except Exception as e:
            logger.error(f"❌ Failed to update metadata.json after file soft deletion for job {job_id}: {str(e)}")

    def _update_metadata_json_for_building(self, building_id: str) -> None:
        """
        Update metadata.json in S3 with current state of files for a building.
        This rebuilds the metadata from the current database state.

        Args:
            building_id: Building ID to update metadata for
        """
        try:
            # Get current active files for the building
            files, _ = self._repository.get_files(building_id, limit=1000, offset=0, search=None, deleted=False)

            # Get jobs associated with this building
            jobs = self._building_job_relation_repository_impl.get_jobs(building_id)

            # Use the first job for S3 structure (for backward compatibility)
            if jobs and len(jobs) > 0:
                job_id = jobs[0].id
                job_name = jobs[0].name
            else:
                job_id = building_id
                job_name = "Unknown Job"

            # Convert files to metadata format
            file_metadata = [DomainFileMetadataModel(
                id=file.id,
                name=file.file_name,
                path=file.file_path,
                content_type=file.content_type,
                type=file.type
            ) for file in files]

            # Upload updated metadata.json (replaces existing metadata entirely)
            self._s3_storage_impl.update_metadata_json(
                job_id=job_id,  # Using job_id for S3 path (backward compatibility)
                job_name=job_name,
                building_ids=[building_id],
                files=file_metadata,
            )

        except Exception as e:
            logger.error(f"❌ Failed to update metadata.json for building {building_id}: {str(e)}")
            raise

    def _update_metadata_json_for_project(self, job_id: str) -> None:
        """
        Update metadata.json in S3 with current state of files for a job/project.

        This method exists for backward compatibility with code that expects
        project-based updates. It delegates to the building-based implementation.

        Args:
            job_id: Job ID to update metadata for
        """
        try:
            # Get building_id from job
            buildings = self._building_job_relation_repository_impl.get_buildings(job_id)

            if not buildings or len(buildings) == 0:
                logger.warning(f"No buildings found for job {job_id}")
                return

            # Use first building (for projects with multiple buildings, this updates for the first one)
            building_id = buildings[0].id

            # Delegate to building-based update
            self._update_metadata_json_for_building(building_id)

        except Exception as e:
            logger.error(f"❌ Failed to update metadata.json for job {job_id}: {str(e)}")
            raise

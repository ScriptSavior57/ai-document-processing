import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from fastapi.responses import JSONResponse

from app.application.dependencies.step_function_provider import (
    StepFunctionClientDep,
    get_step_function_client,
)
from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.job_dtos import (
    AnalyzeJobRequestDto,
    AnalyzeJobResponseDto,
    ApplicationJobCreateRequestDto,
    ApplicationJobDetailedResponseDto,
    ApplicationJobExpandResponseDto,
    ApplicationJobGenerationStatusResponseDto,
    ApplicationJobPaginatedResponseDto,
    ApplicationJobResponseDto,
    ApplicationJobSummaryResponseDto,
    ApplicationJobUpdateRequestDto,
    DrawingTypeSummaryDto,
    GenerationStatus,
)
from app.application.dtos.lambda_reponse import LambdaResponse
from app.application.mappers.job_mapper import JobMapper
from app.core.config import get_config
from app.db.models.generation import BatchStatus
from app.domain.services.generation_service_impl import DomainGenerationServiceImpl
from app.domain.services.job_service_impl import DomainJobServiceImpl
from app.infrastructure.external.lambda_client import LambdaClient
from app.infrastructure.repositories.building_repository_impl import (
    BuildingRepositoryImpl,
)
from app.infrastructure.repositories.generation_repository_impl import (
    GenerationRepositoryImpl,
)
from app.infrastructure.repositories.job_repository_impl import (
    JobRepositoryImpl,
)
from app.shared.types.enums import JobUserType

logger = logging.getLogger(__name__)


class ApplicationJobServiceInterface(ABC):
    def get_job(self, job_id: str) -> Optional[ApplicationJobExpandResponseDto]:
        """
        Get a job by ID with expanded data.

        Args:
            job_id: ID of the job to retrieve

        Returns:
            Expanded job response or None if not found
        """
        pass

    def get_jobs(
        self, page: int = 1, countPerPage: int = 10
    ) -> ApplicationJobPaginatedResponseDto:
        """
        Get jobs with pagination.

        Args:
            page: Page number, starting from 1
            countPerPage: Number of items per page

        Returns:
            Paginated response with jobs
        """
        pass

    def create_job(
        self, job: ApplicationJobCreateRequestDto
    ) -> ApplicationJobResponseDto:
        """
        Create a new job.

        Args:
            job: DTO with job creation data

        Returns:
            Created job

        Raises:
            ValueError: If folder_id is provided but folder not found
        """
        pass

    def update_job(
        self, job_id: str, job: ApplicationJobUpdateRequestDto
    ) -> Optional[ApplicationJobResponseDto]:
        """
        Update an existing job.

        Args:
            job_id: ID of the job to update
            job: DTO with job update data

        Returns:
            Updated job or None if job not found

        Raises:
            ValueError: If folder_id is provided but folder not found
        """
        pass

    def soft_delete_job(self, job_id: str) -> bool:
        """
        Soft delete a job.

        Args:
            job_id: ID of the job to soft delete

        Returns:
            True if successful, False if job not found or error occurred
        """
        pass

    def delete_job(self, job_id: str) -> bool:
        """
        Hard delete a job.

        Args:
            job_id: ID of the job to hard delete

        Returns:
            True if successful, False if job not found or error occurred
        """
        pass

    @abstractmethod
    async def analyze_job(
        self, job_id: str, request: AnalyzeJobRequestDto
    ) -> AnalyzeJobResponseDto:
        """
        Start analysis for a job by triggering Step Functions.

        Args:
            job_id: The job ID
            request: Analysis request data

        Returns:
            Analysis response with execution details
        """
        pass

    @abstractmethod
    def get_job_generation_status(self, job_id: str) -> ApplicationJobGenerationStatusResponseDto:
        """
        Get the latest generation status for a given job_id.

        Args:
            job_id: The ID of the job to get generation status for

        Returns:
            ApplicationJobGenerationStatusResponseDto with computed status
        """
        pass


class ApplicationJobServiceImpl(ApplicationJobServiceInterface):
    """Implementation of the job application service interface."""

    def __init__(
        self,
        domain_job_service: Optional[DomainJobServiceImpl] = None,
        step_function_client: Optional[StepFunctionClientDep] = None,
        db_session=None,
    ):
        """
        Initialize with optional dependencies for backward compatibility.
        If dependencies are not provided, they will be created as needed.
        """
        if db_session is None:
            raise ValueError("db_session is required")

        self.db_session = db_session
        logger.debug("ProjectServiceImpl initialized with provided session")

        # Prepare common repositories for downstream services
        building_repository = BuildingRepositoryImpl(self.db_session)

        if domain_job_service:
            self.domain_job_service = domain_job_service
        else:
            # Legacy initialization for backward compatibility
            job_repository = JobRepositoryImpl(self.db_session)
            self.domain_job_service = DomainJobServiceImpl(
                job_repository,
                building_repository=building_repository,
            )
        # Initialize other services for legacy code
        generation_repository = GenerationRepositoryImpl(self.db_session)
        self._generation_service = DomainGenerationServiceImpl(generation_repository)

        # Store mappers and clients
        if step_function_client:
            self.step_function_client = step_function_client
        else:
            self.step_function_client = get_step_function_client()

    def get_jobs(
        self, page: int = 1, countPerPage: int = 10
    ) -> ApplicationJobPaginatedResponseDto:
        """
        Get jobs with pagination.
        Args:
            page: Page number, starting from 1
            countPerPage: Number of items per page
        Returns:
            Paginated response with jobs
        """
        # Delegate to the more comprehensive get_jobs_paginated method
        return self.get_jobs_paginated(
            page=page,
            countPerPage=countPerPage,
            search=None,
            expand=False,
            deleted=False,
            userId=None
        )

    def get_jobs_paginated(
        self,
        page: int = 1,
        countPerPage: int = 1000,
        search: Optional[str] = None,
        searchType: Optional[str] = None,
        sortBy: Optional[str] = None,
        expand: bool = False,
        deleted: bool = False,
        userId: Optional[str] = None,
        userRole: Optional[str] = None
    ) -> ApplicationJobPaginatedResponseDto:
        """
        Get jobs with pagination and filtering.
        Args:
            page: Page number, starting from 1
            countPerPage: Number of items per page
            search: Search term for filtering by name
            expand: Whether to include expanded data
            deleted: Whether to include soft-deleted jobs
        Returns:
            Paginated response with jobs
        """
        # Get jobs using domain service with filtering
        jobs, total_count = self.domain_job_service.get_jobs_paginated(
            page=page,
            count_per_page=countPerPage,
            search=search,
            searchType=searchType,
            sortBy=[sortBy] if sortBy else None,
            deleted=deleted,
            user_id=userId,
            user_role=userRole
        )
        # Convert domain models to DTOs
        if expand:
            # Batch fetch generation statuses for all jobs to prevent N+1 queries
            job_ids = [job.id for job in jobs]
            generation_statuses = {}
            if job_ids:
                try:
                    generations_map = self._generation_service.get_generations_by_job_ids(job_ids)
                    for job_id, generation in generations_map.items():
                        generation_statuses[job_id] = self._compute_generation_status(generation)
                except Exception as e:
                    logger.warning(f"Could not fetch generation statuses: {e}")
                    # Set default status for all jobs on error
                    generation_statuses = {job_id: GenerationStatus.NOT_GENERATED for job_id in job_ids}

            # Build expanded job DTOs using generation statuses
            items = []
            for job in jobs:
                project_dto = JobMapper.to_application_job_expand_response_dto(job)
                # Add generation status to the DTO
                project_dto.generationStatus = generation_statuses.get(job.id, GenerationStatus.NOT_GENERATED)
                items.append(project_dto)
        else:
            items = [
                JobMapper.to_application_job_response_dto(job)
                for job in jobs
            ]

        # Calculate total pages
        total_pages = (total_count + countPerPage - 1) // countPerPage if countPerPage > 0 else 0
        # Create metadata
        meta = ApplicationPaginationMetaDto(
            page=page,
            countPerPage=countPerPage,
            totalPages=total_pages,
            totalCount=total_count,
        )
        # Return paginated response
        return ApplicationJobPaginatedResponseDto(
            items=items,
            meta=meta,
        )

    def _compute_generation_status(self, generation) -> GenerationStatus:
        """
        Compute generation status from generation data.
        This is extracted from get_job_generation_status for reusability.
        """
        # If no generation record exists, return not_generated
        if not generation:
            return GenerationStatus.NOT_GENERATED

        # Collect all batch statuses
        batch_statuses = [
            generation.batch_1_status,
            generation.batch_2_status,
            generation.batch_3_status,
            generation.batch_4_status,
            generation.batch_5_status,
        ]

        # Convert string status values to enum for comparison
        normalized_statuses = []
        for status in batch_statuses:
            if isinstance(status, str):
                try:
                    normalized_status = BatchStatus(status)
                except ValueError:
                    normalized_status = status
            else:
                normalized_status = status
            normalized_statuses.append(normalized_status)

        # Business logic:
        # 1. If has any "fail" in batch_x_status -> return "fail"
        if any(status == BatchStatus.FAIL or (isinstance(status, str) and status.upper() == "FAIL")
               for status in normalized_statuses):
            return GenerationStatus.FAIL

        # 2. If batch_5_status is "success" -> return "success"
        batch_5_status = normalized_statuses[4]  # batch_5_status is the 5th element (index 4)
        if (batch_5_status == BatchStatus.SUCCESS or
            (isinstance(batch_5_status, str) and batch_5_status.upper() == "SUCCESS")):
            return GenerationStatus.SUCCESS

        # 3. Check if all batches are NOT_TRIGGERED -> return "not_generated"
        if all(status == BatchStatus.NOT_TRIGGERED or (isinstance(status, str) and status.upper() == "NOT_TRIGGERED")
               for status in normalized_statuses):
            return GenerationStatus.NOT_GENERATED

        # 4. Else (some batches are TRIGGERED or in progress) -> return "running"
        return GenerationStatus.RUNNING

    def get_job(self, job_id: str) -> Optional[ApplicationJobExpandResponseDto]:
        """
        Get a job by ID with expanded data.
        Args:
            job_id: ID of the job to retrieve
        Returns:
            Expanded job response or None if not found
        """
        # Get job from domain service
        job = self.domain_job_service.get_job(job_id)
        if not job:
            return None
        # Convert domain model to expanded DTO
        return JobMapper.to_application_job_expand_response_dto(job)

    def get_job_detailed(self, job_id: str, user_id: Optional[str] = None) -> Optional[ApplicationJobDetailedResponseDto]:
        """
        Get a job by ID with detailed information including counts and lists.
        Args:
            job_id: ID of the job to retrieve
            user_id: Optional user ID to get relation type
        Returns:
            Detailed job response or None if not found
        """
        # Get detailed job from domain service (returns tuple)
        result = self.domain_job_service.get_job_detailed(job_id)
        if not result:
            return None
        job, detailed_data = result
        # Convert domain model to detailed DTO
        job_dto = JobMapper.to_application_job_detailed_response_dto(job, detailed_data)

        # Get user's relation type if user_id is provided
        if user_id:
            relation_type = self.domain_job_service.job_repository.get_user_job_relation_type(job_id, user_id)
            job_dto.currentUserRelationType = relation_type
            job_dto.isJobPjc = (relation_type == JobUserType.JOB_PJC)

        return job_dto

    def create_job(
        self, job: ApplicationJobCreateRequestDto, userId: str
    ) -> ApplicationJobResponseDto:
        """
        Create a new job.
        Args:
            job: DTO with job creation data
        Returns:
            Created job
        Raises:
            ValueError: If folder_id is provided but folder not found
        """
        # Convert DTO to domain model
        domain_job = JobMapper.to_domain_job_create_model(job)
        # Create job using domain service
        created_job = self.domain_job_service.create_job(domain_job, userId)
        self.get_job(created_job.id)  # Ensure job was created successfully
        # Convert domain model to DTO
        return JobMapper.to_application_job_response_dto(created_job)

    def update_job(
        self, job_id: str, job: ApplicationJobUpdateRequestDto
    ) -> Optional[ApplicationJobResponseDto]:
        """
        Update an existing job.
        Args:
            job_id: ID of the job to update
            job: DTO with job update data
        Returns:
            Updated job or None if job not found
        Raises:
            ValueError: If folder_id is provided but folder not found
        """
        # Convert DTO to domain model, passing the job_id
        domain_job_update = JobMapper.to_domain_job_update_model(
            job_id=job_id,
            job=job
        )
        # Update job using domain service
        updated_job = self.domain_job_service.update_job(
            job_id, domain_job_update
        )
        # If job not found, return None
        if not updated_job:
            return None
        # Convert domain model to DTO
        return JobMapper.to_application_job_response_dto(updated_job)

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
        # Pass through the call directly to propagate any errors
        try:
            self.domain_job_service.soft_delete_job(job_id)
            return True
        except ValueError as e:
            # Check if the error is about not finding the room
            if "not found" in str(e).lower():
                return False
            # Re-raise the exception for other errors (like constraints)
            raise

    def delete_job(self, job_id: str) -> bool:
        """
        Delete a job (hard delete - completely remove from database).
        Args:
            job_id: ID of the job to delete
        Returns:
            True if successful, False if job not found
        Raises:
            ValueError: If job has relationships that prevent deletion
        """
        # Pass through the call directly to propagate any errors - performs hard delete
        try:
            self.domain_job_service.delete_job(job_id)
            return True
        except ValueError as e:
            # Check if the error is about not finding the room
            if "not found" in str(e).lower():
                return False
            # Re-raise the exception for other errors (like constraints)
            raise

    # Inside ApplicationJobServiceImpl class
    async def launch_lambda(self, job_id: str) -> dict:
        """
        Launch a Lambda function with a given job_id after validating its existence.

        Args:
            job_id: ID of the job (drawing)

        Returns:
            Lambda invocation response as a dictionary

        Raises:
            HTTPException: If job not found
            Exception: If Lambda invocation fails
        """
        # Check if job exists
        job = self.domain_job_service.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")

        try:
            lambda_client = LambdaClient()
            response = lambda_client.invoke_function(
                function_name="your_lambda_function_name",  #TODO: Replace with actual Lambda name
                payload={"job_id": job_id}
            )
            return response
        except Exception as e:
            raise Exception(f"Failed to invoke Lambda: {str(e)}")

    def launch_analysis(
        self,
        job_id: str,
        job_type: str,
        operation: str
    ) -> LambdaResponse:
        """
        Launch analysis for a job through the domain service.

        Args:
            job_id: The ID of the job to analyze
            job_type: The type of analysis job to run
            operation: The operation to perform (upload or migrate)

        Returns:
            LambdaResponse with job execution status and output
        """
        # Verify job exists first
        job = self.get_job_detailed(job_id)
        if not job:
            return JSONResponse(
                status_code=404,
                content=ErrorResponseDto(
                    code="PROJECT_404",
                    messages=[MessageDto(message=f"Job with ID {job_id} not found")]
                ).dict(),
            )
        generation = self._generation_service.get_generation_by_job_id(job_id)

        # Launch analysis through domain service
        result = self.domain_job_service.launch_analysis(
            job_id=job_id,
            job_type=job_type,
            operation=operation,
            generation_id=generation.id
        )
        return result

    async def analyze_job(
        self, job_id: str, request: AnalyzeJobRequestDto
    ) -> AnalyzeJobResponseDto:
        """
        Start analysis for a job by triggering Step Functions.
        """
        try:
            # Always create a new generation for each analysis request
            if request.generation_id:
                # If generation_id is provided, use it (for retry scenarios)
                generation_id = request.generation_id
                logger.info(f"Using provided generation_id: {generation_id}")
            else:
                # Create a new generation for this analysis run
                from app.domain.models.generation_models import (
                    DomainGenerationCreateModel,
                )
                generation = self._generation_service.create_generation(
                    DomainGenerationCreateModel(job_id=job_id)
                )
                generation_id = generation.id
                logger.info(f"Created new generation_id: {generation_id} for job {job_id}")
            logger.info(f"Starting analysis for job {job_id} with generation {generation_id}")
            # Prepare input data for Step Functions
            input_data = {
                "job_id": job_id,
                "generation_id": generation_id,
                **(request.metadata or {})
            }
            # Get Step Function ARN from config
            config = get_config()
            state_machine_arn = config.aws.step_function_arn or "file-processing-pipeline-batch5"
            # Start Step Functions execution
            response = await self.step_function_client.start_execution(
                state_machine_arn=state_machine_arn,
                execution_name=f"start-analysis-{job_id}-{datetime.now().strftime('%Y-%m-%d-%H-%M-%S-%f')}",
                input_data=input_data
            )
            logger.info(f"Step Functions execution started: {response['executionArn']}")
            return AnalyzeJobResponseDto(
                execution_arn=response["executionArn"],
                status="RUNNING",
                start_date=response["startDate"],
                message=f"Analysis started for job {job_id}"
            )
        except Exception as e:
            logger.error(f"Failed to start analysis for job {job_id}: {str(e)}")
            raise
    def get_job_generation_status(self, job_id: str) -> ApplicationJobGenerationStatusResponseDto:
        """
        Get the latest generation status for a given job_id.
        Args:
            job_id: The ID of the job to get generation status for
        Returns:
            ApplicationJobGenerationStatusResponseDto with computed status
        """
        try:
            # Try to get the latest generation for this job
            generation = self._generation_service.get_generation_by_job_id(job_id)
            # If no generation record exists, return not_generated
            if not generation:
                return ApplicationJobGenerationStatusResponseDto(
                    status=GenerationStatus.NOT_GENERATED
                )
            # Collect all batch statuses
            batch_statuses = [
                generation.batch_1_status,
                generation.batch_2_status,
                generation.batch_3_status,
                generation.batch_4_status,
                generation.batch_5_status,
            ]
            # Convert string status values to enum for comparison
            # Handle both string and enum values
            normalized_statuses = []
            for status in batch_statuses:
                if isinstance(status, str):
                    # Convert string to BatchStatus enum
                    try:
                        normalized_status = BatchStatus(status)
                    except ValueError:
                        # If string doesn't match enum, use as is for comparison
                        normalized_status = status
                else:
                    normalized_status = status
                normalized_statuses.append(normalized_status)
            # Business logic:
            # 1. If has any "fail" in batch_x_status -> return "fail"
            if any(status == BatchStatus.FAIL or (isinstance(status, str) and status.upper() == "FAIL")
                   for status in normalized_statuses):
                return ApplicationJobGenerationStatusResponseDto(
                    status=GenerationStatus.FAIL
                )
            # 2. If batch_5_status is "success" -> return "success"
            batch_5_status = normalized_statuses[4]  # batch_5_status is the 5th element (index 4)
            if (batch_5_status == BatchStatus.SUCCESS or
                (isinstance(batch_5_status, str) and batch_5_status.upper() == "SUCCESS")):
                return ApplicationJobGenerationStatusResponseDto(
                    status=GenerationStatus.SUCCESS
                )
            # 3. Check if all batches are NOT_TRIGGERED -> return "not_generated"
            #    This handles the case where a generation record exists but nothing has actually started
            if all(status == BatchStatus.NOT_TRIGGERED or (isinstance(status, str) and status.upper() == "NOT_TRIGGERED")
                   for status in normalized_statuses):
                return ApplicationJobGenerationStatusResponseDto(
                    status=GenerationStatus.NOT_GENERATED
                )
            # 4. Else (some batches are TRIGGERED or in progress) -> return "running"
            #    Database stores "TRIGGERED" but API returns "running" for better semantics
            return ApplicationJobGenerationStatusResponseDto(
                status=GenerationStatus.RUNNING
            )
        except Exception as e:
            # If any error occurs (e.g., generation not found), return not_generated
            logger.warning(f"Error getting generation status for job {job_id}: {str(e)}")
            return ApplicationJobGenerationStatusResponseDto(
                status=GenerationStatus.NOT_GENERATED
            )
    def get_job_summary(self, job_id: str) -> Optional[ApplicationJobSummaryResponseDto]:
        """
        Get job summary data including entity counts by drawing type.
        Args:
            job_id: The ID of the job to get summary for
        Returns:
            ApplicationJobSummaryResponseDto with summary data or None if job not found
        """
        try:
            # Get job to verify it exists and get basic info
            job = self.domain_job_service.get_job(job_id)
            if not job:
                return None
            # Get the latest generation for extraction date
            generation = self._generation_service.get_generation_by_job_id(job_id)
            extraction_date = None
            if generation and generation.batch_5_status == BatchStatus.SUCCESS:
                extraction_date = generation.updated_at
            # Get job summary data from domain service
            summary_data = self.domain_job_service.get_job_summary_data(job_id)
            if not summary_data:
                # If no data available, return basic job info with zero counts
                return ApplicationJobSummaryResponseDto(
                    job_name=job.name,
                    extraction_date=extraction_date,
                    source_files=[],
                    source_files_by_type={},
                    buildings=[],
                    drawings=DrawingTypeSummaryDto(),
                    table_figures=DrawingTypeSummaryDto(),
                    floors=DrawingTypeSummaryDto(),
                    rooms=DrawingTypeSummaryDto(),
                    equipments=DrawingTypeSummaryDto()
                )
            # Build the response with actual data
            return ApplicationJobSummaryResponseDto(
                job_name=job.name,
                extraction_date=extraction_date,
                source_files=summary_data.get('source_files', []),
                source_files_by_type=summary_data.get('source_files_by_type', {}),
                buildings=summary_data.get('buildings', []),
                drawings=self._build_drawing_type_summary(summary_data.get('drawings', {})),
                table_figures=self._build_drawing_type_summary(summary_data.get('table_figures', {})),
                floors=self._build_drawing_type_summary(summary_data.get('floors', {})),
                rooms=self._build_drawing_type_summary(summary_data.get('rooms', {})),
                equipments=self._build_drawing_type_summary(summary_data.get('equipments', {}))
            )
        except Exception as e:
            logger.error(f"Error getting job summary for job {job_id}: {str(e)}")
            return None

    def _build_drawing_type_summary(self, counts: dict) -> DrawingTypeSummaryDto:
        """
        Build a DrawingTypeSummaryDto from count data.
        Args:
            counts: Dictionary with drawing type keys and count values
        Returns:
            DrawingTypeSummaryDto with counts and total
        """
        design = counts.get('design', 0)
        structure = counts.get('structure', 0)
        electrical = counts.get('electrical', 0)
        mechanical = counts.get('mechanical', 0)
        other = counts.get('other', 0)
        return DrawingTypeSummaryDto(
            design=design,
            structure=structure,
            electrical=electrical,
            mechanical=mechanical,
            other=other,
            total=design + structure + electrical + mechanical + other
        )

    def get_job_summary_excel_data(self, job_id: str, drawing_types: Optional[list] = None) -> dict:
        """
        Get job summary data formatted for Excel export with optional drawing type filtering.
        Args:
            job_id: The ID of the job to get summary for
            drawing_types: Optional list of drawing types to filter by
        Returns:
            Dictionary with entity data formatted for Excel export
        """
        try:
            # Use the existing get_job_summary method to get properly formatted data
            summary_data = self.get_job_summary(job_id)
            if not summary_data:
                # Return empty data structure
                return {
                    'drawings': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                    'table_figures': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                    'floors': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                    'rooms': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                    'equipments': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0}
                }
            # Process each entity type using the existing DrawingTypeSummaryDto data
            result = {}
            entity_summaries = {
                'drawings': summary_data.drawings,
                'table_figures': summary_data.table_figures,
                'floors': summary_data.floors,
                'rooms': summary_data.rooms,
                'equipments': summary_data.equipments
            }
            for entity_type, entity_summary in entity_summaries.items():
                if drawing_types:
                    # Filter by specified drawing types
                    filtered_data = {}
                    for dtype in ['design', 'structure', 'electrical', 'mechanical', 'other']:
                        if dtype in drawing_types:
                            filtered_data[dtype] = getattr(entity_summary, dtype, 0)
                        else:
                            filtered_data[dtype] = 0
                    filtered_data['total'] = sum(filtered_data.values())
                    result[entity_type] = filtered_data
                else:
                    # Include all data from the DrawingTypeSummaryDto
                    result[entity_type] = {
                        'design': entity_summary.design,
                        'structure': entity_summary.structure,
                        'electrical': entity_summary.electrical,
                        'mechanical': entity_summary.mechanical,
                        'other': entity_summary.other,
                        'total': entity_summary.total
                    }
            return result
        except Exception as e:
            logger.error(f"Error getting job summary excel data for job {job_id}: {str(e)}")
            # Return empty data structure on error
            return {
                'drawings': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                'figures': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                'floors': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                'rooms': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0},
                'equipments': {'design': 0, 'structure': 0, 'electrical': 0, 'mechanical': 0, 'other': 0, 'total': 0}
            }
    def get_job_entities_for_excel(self, job_id: str, drawing_types: Optional[list] = None) -> dict:
        """
        Get job entities data for Excel export with optional drawing type filtering.
        Args:
            job_id: The ID of the job to get entities for
            drawing_types: Optional list of drawing types to filter by (e.g., ['mechanical', 'design'])
        Returns:
            Dictionary with entity data for Excel dump sheet
        """
        try:
            # Import models directly
            from app.db.models.drawing import Drawing
            from app.db.models.equipment import Equipment
            from app.db.models.floor import Floor
            from app.db.models.room import Room
            from app.db.models.table_figure import TableFigure
            from app.shared.types.enums import DrawingTypeEnum
            # Get database session
            db = self.db_session
            result = {}
            # Debug logging
            logger.info(f"Getting entities for job {job_id} with drawing_types: {drawing_types}")
            # Convert frontend drawing_types to enum values
            enum_drawing_types = []
            if drawing_types:
                for dt in drawing_types:
                    # Convert lowercase string to corresponding enum
                    if dt == 'design':
                        enum_drawing_types.append(DrawingTypeEnum.design)
                    elif dt == 'structure':
                        enum_drawing_types.append(DrawingTypeEnum.structure)
                    elif dt == 'electrical':
                        enum_drawing_types.append(DrawingTypeEnum.electrical)
                    elif dt == 'mechanical':
                        enum_drawing_types.append(DrawingTypeEnum.mechanical)
                    elif dt == 'other':
                        enum_drawing_types.append(DrawingTypeEnum.other)
                logger.info(f"Converted drawing_types {drawing_types} to enum values: {enum_drawing_types}")
            # Helper function to get entities with filtering
            def get_entities_for_type(entity_model, entity_type_name):
                try:
                    # Base query - get all entities for this job
                    base_query = db.query(entity_model).filter(
                        entity_model.job_id == job_id,
                        entity_model.deleted_at.is_(None)
                    )
                    # Get total count for debugging
                    total_count = base_query.count()
                    logger.info(f"Total {entity_type_name} count for job {job_id}: {total_count}")
                    # Get distinct uploaded_drawing_type values for debugging
                    distinct_types = db.query(entity_model.uploaded_drawing_type).filter(
                        entity_model.job_id == job_id,
                        entity_model.deleted_at.is_(None)
                    ).distinct().all()
                    logger.info(f"Distinct uploaded_drawing_type values for {entity_type_name}: {[t[0] for t in distinct_types]}")
                    # Apply drawing type filtering if specified
                    if enum_drawing_types:
                        # Filter by enum drawing types
                        filtered_query = base_query.filter(
                            entity_model.uploaded_drawing_type.in_(enum_drawing_types)
                        )
                        entities = filtered_query.all()
                        logger.info(f"Filtered {entity_type_name} count (filter: {enum_drawing_types}): {len(entities)}")
                    else:
                        entities = base_query.all()
                        logger.info(f"Unfiltered {entity_type_name} count: {len(entities)}")
                    # Convert to dictionary format
                    entity_dicts = []
                    for entity in entities:
                        # Convert enum to string for display
                        uploaded_drawing_type = entity.uploaded_drawing_type
                        if uploaded_drawing_type:
                            # Handle enum value - convert to lowercase string
                            if hasattr(uploaded_drawing_type, 'value'):
                                uploaded_drawing_type_str = uploaded_drawing_type.value
                            else:
                                uploaded_drawing_type_str = str(uploaded_drawing_type).lower()
                        else:
                            uploaded_drawing_type_str = 'other'
                        # Create basic entity dict with UI-visible fields only
                        entity_dict = {
                            'id': entity.id,
                            'name': entity.name,
                            'uploaded_drawing_type': uploaded_drawing_type_str
                        }
                        # Add entity-specific fields matching UI display (union of list + detail views)
                        if entity_type_name == 'drawings':
                            # UI fields from list + detail views:
                            # List: ID, Source File Name, Page, Name, Extracted Drawing Type
                            # Detail: ID, Drawing Name, Drawing Type, Source File Name, Page, Extracted Type
                            entity_dict.update({
                                'file': getattr(entity, 'file', '') or '',          # Source file name
                                'page': getattr(entity, 'page', '') or '',          # Page
                                'extracted_type': getattr(entity, 'extracted_type', '') or ''  # Extracted type
                                # uploaded_drawing_type already added above as drawing type
                            })
                        elif entity_type_name == 'table_figures':
                            # UI fields from list + detail views:
                            # List: ID, Table Name, Extracted Type (based on previous analysis)
                            # Detail: ID, Table Name, Extracted Type
                            entity_dict.update({
                                'extracted_type': getattr(entity, 'extracted_type', '') or ''  # Extracted type
                                # uploaded_drawing_type already added above
                            })
                        elif entity_type_name == 'floors':
                            # UI fields from list + detail views:
                            # List: ID, Floor Name
                            # Detail: ID, Floor Name
                            # No additional fields beyond base (id, name, uploaded_drawing_type)
                            pass
                        elif entity_type_name == 'rooms':
                            # UI fields from list + detail views:
                            # List: ID, Room Name
                            # Detail: ID, Room Name
                            # No additional fields beyond base (id, name, uploaded_drawing_type)
                            pass
                        elif entity_type_name == 'equipments':
                            # UI fields from list + detail views (based on previous analysis):
                            # List: ID, Equipment Name, Equipment Code
                            # Detail: ID, Equipment Name, Equipment Code, Extracted Type
                            entity_dict.update({
                                'code': getattr(entity, 'code', '') or '',            # Equipment code
                                'extracted_type': getattr(entity, 'extracted_type', '') or ''  # Extracted type
                                # uploaded_drawing_type already added above
                            })
                        entity_dicts.append(entity_dict)
                    logger.info(f"Final {entity_type_name} result: {len(entity_dicts)} items")
                    if entity_dicts:
                        logger.info(f"Sample {entity_type_name} entity: {entity_dicts[0]}")
                    return entity_dicts
                except Exception as e:
                    logger.error(f"Error getting {entity_type_name}: {str(e)}")
                    return []
            # Get entities for each type
            result['drawings'] = get_entities_for_type(Drawing, 'drawings')
            result['table_figures'] = get_entities_for_type(TableFigure, 'table_figures')
            result['floors'] = get_entities_for_type(Floor, 'floors')
            result['rooms'] = get_entities_for_type(Room, 'rooms')
            result['equipments'] = get_entities_for_type(Equipment, 'equipments')
            # Final summary log
            total_entities = sum(len(result[key]) for key in result.keys())
            logger.info(f"Total entities retrieved for Excel: {total_entities}")
            for entity_type, entities in result.items():
                logger.info(f"  {entity_type}: {len(entities)} items")
            return result
        except Exception as e:
            logger.error(f"Error getting job entities for excel export for job {job_id}: {str(e)}")
            # Return empty data structure on error
            return {
                'drawings': [],
                'table_figures': [],
                'floors': [],
                'rooms': [],
                'equipments': []
            }

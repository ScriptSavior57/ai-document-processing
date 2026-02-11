from app.application.dtos.building_dtos import ApplicationBuildingSimpleResponseDto
from app.application.dtos.job_dtos import (
    ApplicationJobCreateRequestDto,
    ApplicationJobDetailedResponseDto,
    ApplicationJobExpandResponseDto,
    ApplicationJobPaginatedResponseDto,
    ApplicationJobSimpleResponseDto,
    ApplicationJobUpdateRequestDto,
)
from app.application.mappers.generation_mapper import GenerationMapper
from app.domain.models.job_models import (
    DomainJobCreateModel,
    DomainJobExpandResponseModel,
    DomainJobResponseModel,
    DomainJobUpdateModel,
)


class JobMapper:
    """Mapper class for converting between Job domain models and DTOs."""

    @staticmethod
    def to_application_job_response_dto(
        job: DomainJobResponseModel,
    ) -> ApplicationJobExpandResponseDto:
        """
        Convert Job domain model to JobResponse DTO.

        Args:
            job: The Job domain model to convert

        Returns:
            JobResponse: The converted response DTO
        """
        # Map generations if they exist
        generations_dto = None
        if job.generations:
            generations_dto = [
                GenerationMapper.to_application_generation_response_dto(gen)
                for gen in job.generations
            ]

        return ApplicationJobExpandResponseDto(
            id=job.id,
            jobCode=job.job_code,
            name=job.name,
            description=job.description,
            yearBuilt=job.year_built,
            status=job.status,
            summary=job.summary,
            jvmClientCode=job.jvm_client_code,
            clientName=job.client_name,
            createdAt=job.created_at,
            updatedAt=job.updated_at,
            deletedAt=job.deleted_at,
            generations=generations_dto,
        )

    @staticmethod
    def to_application_job_expand_response_dto(
        job: DomainJobExpandResponseModel,
    ) -> ApplicationJobExpandResponseDto:
        # Map generations if they exist
        generations_dto = None
        if job.generations:
            generations_dto = [
                GenerationMapper.to_application_generation_response_dto(gen)
                for gen in job.generations
            ]

        return ApplicationJobExpandResponseDto(
            id=job.id,
            jobCode=job.job_code,
            name=job.name,
            status=job.status,
            yearBuilt=job.year_built,
            createdAt=job.created_at,
            updatedAt=job.updated_at,
            deletedAt=job.deleted_at,
            summary=job.summary,
            description=job.description,
            jvmClientCode=job.jvm_client_code,
            clientName=job.client_name,
            generations=generations_dto,
        )

    @staticmethod
    def to_application_job_detailed_response_dto(
        job: DomainJobExpandResponseModel,
        detailed_data: dict,
    ) -> ApplicationJobDetailedResponseDto:
        """
        Convert Job domain model to JobDetailedResponse DTO.
        Uses the detailed data dictionary passed from the domain service.

        Args:
            job: The Job domain model
            detailed_data: Dictionary containing counts and entity lists

        Returns:
            JobDetailedResponse: The converted detailed response DTO with actual data
        """

        try:
            # Get counts from the detailed data dictionary
            count_drawings = detailed_data.get('count_drawings', 0)
            count_table_figures = detailed_data.get('count_table_figures', 0)
            count_floors = detailed_data.get('count_floors', 0)
            count_rooms = detailed_data.get('count_rooms', 0)
            count_elements = detailed_data.get('count_elements', 0)

            # Get entity lists from the detailed data dictionary
            drawings = detailed_data.get('drawings_list', [])
            table_figures = detailed_data.get('table_figures_list', [])
            floors = detailed_data.get('floors_list', [])
            rooms = detailed_data.get('rooms_list', [])
            elements = detailed_data.get('elements_list', [])

            # Convert to simple response DTOs
            drawing_dtos = [
                ApplicationJobSimpleResponseDto(id=d.id, name=d.name)
                for d in drawings
            ]

            table_figure_dtos = [
                ApplicationJobSimpleResponseDto(id=f.id, name=f.name)
                for f in table_figures
            ]

            floor_dtos = [
                ApplicationJobSimpleResponseDto(id=f.id, name=f.name)
                for f in floors
            ]

            room_dtos = [
                ApplicationJobSimpleResponseDto(id=r.id, name=r.name)
                for r in rooms
            ]

            element_dtos = [
                ApplicationJobSimpleResponseDto(id=e.id, name=e.name)
                for e in elements
            ]

            if job.buildings:
                buildings_dto = [
                    ApplicationBuildingSimpleResponseDto(id=b.id, name=b.name)
                    for b in job.buildings
                ]
            else:
                buildings_dto = None

            # Get user lists from the detailed data dictionary
            pjc_users = detailed_data.get('pjc_users', [])
            job_pjc_users = detailed_data.get('job_pjc_users', [])
            staff_users = detailed_data.get('staff_users', [])

            # Convert user lists to name strings
            pjc_user_names = [f"{u.last_name}{u.first_name}" for u in pjc_users]
            job_pjc_user_names = [f"{u.last_name}{u.first_name}" for u in job_pjc_users]
            staff_user_names = [f"{u.last_name}{u.first_name}" for u in staff_users]

            # Extract user IDs for form population
            pjc_user_ids = [u.id for u in pjc_users]
            job_pjc_user_ids = [u.id for u in job_pjc_users]
            staff_user_ids = [u.id for u in staff_users]

            return ApplicationJobDetailedResponseDto(
                id=job.id,
                jobCode=job.job_code,
                name=job.name,
                job_code=job.job_code,
                jvm_client_code=job.jvm_client_code,
                client_name=job.client_name,
                description=job.description,
                yearBuilt=job.year_built,
                status=job.status,
                summary=job.summary,
                jvmClientCode=job.jvm_client_code,
                clientName=job.client_name,
                createdAt=job.created_at,
                updatedAt=job.updated_at,
                deletedAt=job.deleted_at,
                # Actual counts from domain service
                countOfDrawings=count_drawings,
                countOfTableFigures=count_table_figures,
                countOfFloors=count_floors,
                countOfRooms=count_rooms,
                countOfElements=count_elements,
                # Actual entity lists from domain service
                drawings=drawing_dtos,
                table_figures=table_figure_dtos,
                floors=floor_dtos,
                rooms=room_dtos,
                elements=element_dtos,
                buildings=buildings_dto,
                # User lists by type
                pjcUsers=pjc_user_names,
                jobPjcUsers=job_pjc_user_names,
                staffUsers=staff_user_names,
                # User IDs for form population
                pjcUserIds=pjc_user_ids,
                jobPjcUserIds=job_pjc_user_ids,
                staffUserIds=staff_user_ids,
            )
        except Exception as e:
            # Log error and return default values if something goes wrong
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error creating job detailed response: {e}", exc_info=True)

            # Return with default values as fallback
            return ApplicationJobDetailedResponseDto(
                id=job.id,
                jobCode=job.job_code,
                name=job.name,
                job_code=job.job_code,
                jvm_client_code=job.jvm_client_code,
                client_name=job.client_name,
                description=job.description,
                yearBuilt=job.year_built,
                status=job.status,
                summary=job.summary,
                jvmClientCode=job.jvm_client_code,
                clientName=job.client_name,
                createdAt=job.created_at,
                updatedAt=job.updated_at,
                deletedAt=job.deleted_at,
                # Default values as fallback
                countOfDrawings=0,
                countOfTableFigures=0,
                countOfFloors=0,
                countOfRooms=0,
                countOfElements=0,
                drawings=[],
                table_figures=[],
                floors=[],
                rooms=[],
                elements=[],
                pjcUsers=[],
                jobPjcUsers=[],
                staffUsers=[],
                pjcUserIds=[],
                jobPjcUserIds=[],
                staffUserIds=[],
            )

    @staticmethod
    def to_domain_job_create_model(
        job: ApplicationJobCreateRequestDto,
    ) -> DomainJobCreateModel:
        """Convert DTO to domain create model."""
        return DomainJobCreateModel(
            name=job.name,
            description=job.description,
            year_built=job.yearBuilt,
            jvm_client_code=job.jvmClientCode,
            client_name=job.clientName,
            job_code=job.jobCode,
        )

    @staticmethod
    def to_domain_job_update_model(
        job_id: str,
        job: ApplicationJobUpdateRequestDto,
    ) -> DomainJobUpdateModel:
        """
        Convert DTO to domain update model.

        Args:
            job_id: ID of the job to update
            job: DTO with job update data

        Returns:
            Domain update model
        """
        return DomainJobUpdateModel(
            id=job_id,
            name=job.name,
            summary=job.summary,
            description=job.description,
            year_built=job.yearBuilt,
            jvm_client_code=job.jvmClientCode,
            client_name=job.clientName,
            job_code=job.jobCode,
        )

    @staticmethod
    def to_paginated_response(
        jobs: DomainJobResponseModel,
    ) -> ApplicationJobPaginatedResponseDto:
        """
        Create a paginated response DTO from a domain job model.

        Args:
            jobs: The domain model representing a job (should be a single job instance).

        Returns:
            ApplicationJobPaginatedResponseDto: The paginated response DTO containing job information.
        """
        # Construct the expanded job response DTO
        job_dto = ApplicationJobExpandResponseDto(
            id=jobs.id,
            jobCode=jobs.job_code,
            name=jobs.name,
            description=jobs.description,
            yearBuilt=jobs.year_built,
            status=jobs.status,
            summary=jobs.summary,
            jvmClientCode=jobs.jvm_client_code,
            clientName=jobs.client_name,
            createdAt=jobs.created_at,
            updatedAt=jobs.updated_at,
            deletedAt=jobs.deleted_at,
        )

        # Return proper paginated response
        from app.application.dtos.base_response import ApplicationPaginationMetaDto
        meta = ApplicationPaginationMetaDto(
            page=1,
            countPerPage=1,
            totalPages=1,
            totalCount=1,
        )

        return ApplicationJobPaginatedResponseDto(
            items=[job_dto],
            meta=meta,
        )


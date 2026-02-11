from typing import Dict, List, Optional

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.building_dtos import (
    ApplicationBuildingCreateRequestDto,
    ApplicationBuildingExpandResponseDto,
    ApplicationBuildingPaginatedResponseDto,
    ApplicationBuildingUpdateRequestDto,
)
from app.application.dtos.job_dtos import ApplicationJobSimpleResponseDto
from app.domain.models.building_models import (
    DomainBuildingCreateModel,
    DomainBuildingFilterModel,
    DomainBuildingPaginationModel,
    DomainBuildingResponseModel,
    DomainBuildingUpdateModel,
)


class BuildingMapper:
    """Mapper class for converting between Building domain models and DTOs."""

    @staticmethod
    def to_domain_building_create_model(
        req: ApplicationBuildingCreateRequestDto,
    ) -> DomainBuildingCreateModel:
        """Convert DTO to domain create model"""
        return DomainBuildingCreateModel(
            name=req.name,
        )

    @staticmethod
    def to_domain_building_update_model(
        building_id: str,
        req: ApplicationBuildingUpdateRequestDto,
    ) -> DomainBuildingUpdateModel:
        """Convert DTO to domain update model"""
        return DomainBuildingUpdateModel(
            id=building_id,
            name=req.name if req.name is not None else "",
        )

    @staticmethod
    def to_domain_building_filter_model(
        name: Optional[str] = None,
        job_id: Optional[str] = None,
    ) -> DomainBuildingFilterModel:
        """Convert filter parameters to domain filter model"""
        return DomainBuildingFilterModel(
            name=name,
            job_id=job_id,
        )

    @staticmethod
    def to_domain_building_pagination_model(
        page: int = 1,
        count_per_page: int = 10,
    ) -> DomainBuildingPaginationModel:
        """Convert pagination parameters to domain pagination model"""
        return DomainBuildingPaginationModel(
            page=page,
            count_per_page=count_per_page,
        )

    @staticmethod
    def to_application_building_response_dto(
        building: DomainBuildingResponseModel,
    ) -> ApplicationBuildingExpandResponseDto:
        """Convert Building domain model to Building response DTO with related entities"""
        # Map jobs to simple DTOs
        jobs = []
        if building.jobs:
            for job in building.jobs:
                jobs.append(
                    ApplicationJobSimpleResponseDto(
                        id=job.get("id", ""),
                        name=job.get("name", ""),
                    )
                )

        return ApplicationBuildingExpandResponseDto(
            id=building.id,
            name=building.name,
            createdAt=building.created_at,
            updatedAt=building.updated_at,
            deletedAt=building.deleted_at,
            jobs=jobs,
            drawings=[]
        )

    @staticmethod
    def to_application_building_expand_response_dto(
        building: DomainBuildingResponseModel,
    ) -> ApplicationBuildingExpandResponseDto:
        """Convert Building domain model to expanded Building response DTO with related entities"""
        # Map jobs to simple DTOs
        jobs = []
        if building.jobs:
            for job in building.jobs:
                jobs.append(
                    ApplicationJobSimpleResponseDto(
                        id=job.get("id", ""),
                        name=job.get("name", ""),
                    )
                )

        return ApplicationBuildingExpandResponseDto(
            id=building.id,
            name=building.name,
            # job_ids=[p.get("id", "") for p in building.jobs]
            # if building.jobs
            # else [],
            createdAt=building.created_at,
            updatedAt=building.updated_at,
            deletedAt=building.deleted_at,
            jobs=jobs,
        )

    @staticmethod
    def to_paginated_response(
        buildings: List[DomainBuildingResponseModel],
        pagination: DomainBuildingPaginationModel,
        expand: bool = False
    ) -> ApplicationBuildingPaginatedResponseDto:
        """
        Create a paginated response from a list of domain models and pagination data.

        Uses the standardized pagination structure with metadata.

        Args:
            buildings: List of domain building models
            pagination: Domain pagination model with metadata
            expand: Whether to include expanded data with related entities
        """
        # Convert domain models to DTOs
        items = []
        for building in buildings:
            if expand:
                # Use expanded DTO with full data
                items.append(BuildingMapper.to_application_building_expand_response_dto(building))
            else:
                # Use standard DTO (now returns ApplicationBuildingExpandResponseDto with empty relations)
                items.append(BuildingMapper.to_application_building_response_dto(building))

        # Create metadata
        meta = ApplicationPaginationMetaDto(
            page=pagination.page,
            countPerPage=pagination.count_per_page,
            totalPages=pagination.total_pages or 0,
            totalCount=pagination.total or 0,
        )

        # Return paginated response
        return ApplicationBuildingPaginatedResponseDto(
            items=items,
            meta=meta,
        )

    @staticmethod
    def domain_dict_to_building_response_dto(
        domain_dict: Dict,
    ) -> ApplicationBuildingExpandResponseDto:
        """Convert domain dictionary to building response DTO"""
        return ApplicationBuildingExpandResponseDto(
            id=domain_dict["id"],
            name=domain_dict["name"],
            createdAt=domain_dict.get("created_at"),
            updatedAt=domain_dict.get("updated_at"),
            deletedAt=domain_dict.get("deleted_at"),
            jobs=[],
            drawings=[]
        )

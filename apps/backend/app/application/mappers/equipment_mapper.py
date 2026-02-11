from typing import List

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.equipment_dtos import (
    ApplicationEquipmentCreateRequestDto,
    ApplicationEquipmentFilterDto,
    ApplicationEquipmentPaginatedResponseDto,
    ApplicationEquipmentPaginationDto,
    ApplicationEquipmentResponseDto,
    ApplicationEquipmentUpdateRequestDto,
)
from app.domain.models.equipment_models import (
    DomainEquipmentCreateModel,
    DomainEquipmentFilterModel,
    DomainEquipmentPaginationModel,
    DomainEquipmentResponseModel,
    DomainEquipmentUpdateModel,
)


class EquipmentMapper:
    @staticmethod
    def to_domain_equipment_create_model(
        dto: ApplicationEquipmentCreateRequestDto,
    ) -> DomainEquipmentCreateModel:
        return DomainEquipmentCreateModel(
            name=dto.name,
            status=dto.status,
            code=dto.code,
            extracted_type=dto.extractedType,
            uploaded_drawing_type=dto.uploadedDrawingType,
            file_id=dto.fileId,
            job_id=dto.jobId,
            generation_id=dto.generationId,
            table_figure_id=dto.tableFigureId,
            room_id=dto.roomId,
        )

    @staticmethod
    def to_domain_equipment_update_model(
        equipment_id: str, dto: ApplicationEquipmentUpdateRequestDto
    ) -> DomainEquipmentUpdateModel:
        return DomainEquipmentUpdateModel(
            id=equipment_id,
            name=dto.name,
            status=dto.status,
            code=dto.code,
            extracted_type=dto.extractedType,
            uploaded_drawing_type=dto.uploadedDrawingType,
            file_id=dto.fileId,
            job_id=dto.jobId,
            generation_id=dto.generationId,
            table_figure_id=dto.tableFigureId,
            room_id=dto.roomId,
        )

    @staticmethod
    def to_domain_equipment_filter_model(
        dto: ApplicationEquipmentFilterDto,
    ) -> DomainEquipmentFilterModel:
        return DomainEquipmentFilterModel(
            search=dto.search,
            status=dto.status,
            code=dto.code,
            job_id=dto.jobId,
            generation_id=dto.generationId,
            table_figure_id=dto.tableFigureId,
            room_id=dto.roomId,
            deleted=dto.deleted,
        )

    @staticmethod
    def to_domain_equipment_pagination_model(
        dto: ApplicationEquipmentPaginationDto,
    ) -> DomainEquipmentPaginationModel:
        return DomainEquipmentPaginationModel(
            page=dto.page,
            count_per_page=dto.countPerPage,
            total=dto.total,
            total_pages=dto.totalPages,
        )

    @staticmethod
    def to_application_equipment_response_dto(
        domain_model: DomainEquipmentResponseModel,
    ) -> ApplicationEquipmentResponseDto:
        return ApplicationEquipmentResponseDto(
            id=domain_model.id,
            name=domain_model.name,
            status=domain_model.status,
            code=domain_model.code,
            extractedType=domain_model.extracted_type,
            uploadedDrawingType=domain_model.uploaded_drawing_type,
            fileId=domain_model.file_id,
            jobId=domain_model.job_id,
            generationId=domain_model.generation_id,
            tableFigureId=domain_model.table_figure_id,
            roomId=domain_model.room_id,
            createdAt=domain_model.created_at,
            updatedAt=domain_model.updated_at,
            deletedAt=domain_model.deleted_at,
        )


    @staticmethod
    def to_application_pagination_meta_dto(
        page: int,
        count_per_page: int,
        total_count: int,
    ) -> ApplicationPaginationMetaDto:
        # Calculate total pages
        total_pages = (total_count + count_per_page - 1) // count_per_page if count_per_page > 0 else 0

        return ApplicationPaginationMetaDto(
            page=page,
            countPerPage=count_per_page,
            totalPages=total_pages,
            totalCount=total_count,
        )

    @staticmethod
    def to_paginated_response(
        equipments: List[DomainEquipmentResponseModel],
        page: int,
        count_per_page: int,
        total_count: int,
    ) -> ApplicationEquipmentPaginatedResponseDto:
        """Create a paginated response from a list of domain models"""
        # Convert domain models to DTOs
        equipment_dtos = [EquipmentMapper.to_application_equipment_response_dto(equipment) for equipment in equipments]

        # Create metadata
        meta = EquipmentMapper.to_application_pagination_meta_dto(
            page=page,
            count_per_page=count_per_page,
            total_count=total_count,
        )

        # Return paginated response
        return ApplicationEquipmentPaginatedResponseDto(
            meta=meta,
            items=equipment_dtos,
        )

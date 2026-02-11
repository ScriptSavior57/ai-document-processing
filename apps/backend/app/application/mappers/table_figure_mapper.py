from typing import List, Optional

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.table_figure_dtos import (
    ApplicationTableFigureCreateRequestDto,
    ApplicationTableFigureExpandResponseDto,
    ApplicationTableFigurePaginatedResponseDto,
    ApplicationTableFigureResponseDto,
    ApplicationTableFigureUpdateRequestDto,
)
from app.domain.models.table_figure_models import (
    DomainTableFigureCreateModel,
    DomainTableFigureFilterModel,
    DomainTableFigureResponseModel,
    DomainTableFigureUpdateModel,
)


class TableFigureMapper:
    """Mapper class for TableFigure entities between application and domain layers"""

    @staticmethod
    def to_domain_create_model(dto: ApplicationTableFigureCreateRequestDto) -> DomainTableFigureCreateModel:
        """Convert application create request DTO to domain create model"""
        return DomainTableFigureCreateModel(
            name=dto.name,
            columns=dto.columns,
            column_with_code=dto.columnWithCode,
            records=dto.records,
            job_id=dto.jobId,
            generation_id=dto.generationId,
        )

    @staticmethod
    def to_domain_update_model(id: str, dto: ApplicationTableFigureUpdateRequestDto) -> DomainTableFigureUpdateModel:
        """Convert application update request DTO to domain update model"""
        return DomainTableFigureUpdateModel(
            id=id,
            name=dto.name,
            columns=dto.columns,
            column_with_code=dto.columnWithCode,
            records=dto.records,
            job_id=dto.jobId,
            generation_id=dto.generationId,
        )

    @staticmethod
    def to_domain_filter_model(search: Optional[str] = None, job_id: Optional[str] = None,
                              deleted: Optional[bool] = False) -> DomainTableFigureFilterModel:
        """Convert filter parameters to domain filter model"""
        return DomainTableFigureFilterModel(
            search=search,
            deleted=deleted,
            job_id=job_id,
        )

    @staticmethod
    def to_application_response_dto(domain_model: DomainTableFigureResponseModel) -> ApplicationTableFigureResponseDto:
        """Convert domain response model to application response DTO"""
        return ApplicationTableFigureResponseDto(
            id=domain_model.id,
            name=domain_model.name,
            extractedType=domain_model.extracted_type,
            uploadedDrawingType=domain_model.uploaded_drawing_type,
            columns=domain_model.columns,
            columnWithCode=domain_model.column_with_code,
            records=domain_model.records,
            jobId=domain_model.job_id,
            generationId=domain_model.generation_id,
            createdAt=domain_model.created_at,
            updatedAt=domain_model.updated_at,
            deletedAt=domain_model.deleted_at,
        )

    @staticmethod
    def to_application_expand_response_dto(domain_model: DomainTableFigureResponseModel) -> ApplicationTableFigureExpandResponseDto:
        """Convert domain response model to application expand response DTO (for backward compatibility)"""
        base_dto = TableFigureMapper.to_application_response_dto(domain_model)
        return ApplicationTableFigureExpandResponseDto(**base_dto.dict())

    @staticmethod
    def to_application_paginated_response_dto(
        domain_models: List[DomainTableFigureResponseModel],
        total_count: int,
        page: int,
        count_per_page: int
    ) -> ApplicationTableFigurePaginatedResponseDto:
        """Convert domain models to paginated response DTO with metadata"""
        items = [
            TableFigureMapper.to_application_expand_response_dto(model)
            for model in domain_models
        ]

        total_pages = (total_count + count_per_page - 1) // count_per_page if count_per_page > 0 else 0

        meta = ApplicationPaginationMetaDto(
            page=page,
            countPerPage=count_per_page,
            totalPages=total_pages,
            totalCount=total_count
        )

        return ApplicationTableFigurePaginatedResponseDto(
                meta=meta,
                items=items
            )

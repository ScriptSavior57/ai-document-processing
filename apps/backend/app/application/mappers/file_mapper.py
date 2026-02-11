# apps/backend/app/application/mappers/file_mapper.py
from datetime import datetime
from typing import Dict, List

from app.application.dtos.file_download_dto import FileDownloadResponseDTO
from app.application.dtos.file_dtos import (
    ApplicationFileExpandResponseDto,
    ApplicationFileResponseDto,
    ApplicationFileSaveDto,
    ApplicationFileUpdateDto,
    FileUploadSaveDTO,
)
from app.application.dtos.file_upload_dto import (
    FileUploadRequestDTO,
    FileUploadResponseDTO,
)
from app.domain.models.file_models import (
    DomainFileResponseModel,
    DomainFileSaveModel,
    DomainFileUpdateModel,
    FileItem,
)


class FileMapper:

    @staticmethod
    def to_application_file_save_dto(
        files: List[DomainFileSaveModel],
    ) -> List[ApplicationFileSaveDto]:
        """Convert domain file save model to application DTO."""
        return [
            ApplicationFileSaveDto(
                id=file.id,
                fileName=file.file_name,
                filePath=file.file_path,
                contentType=file.content_type,
                type=file.type,
                jobId=None,  # Files are associated with buildings, not jobs
            )
            for file in files
        ]

    @staticmethod
    def to_application_expanded_response_dto(
        file: DomainFileResponseModel,
    ) -> ApplicationFileExpandResponseDto:
        """Convert domain file response model (File DB model) to application DTO."""
        return ApplicationFileExpandResponseDto(
            id=file.id,
            fileName=file.file_name,
            filePath=file.file_path,
            contentType=file.content_type,
            type=file.type,
            jobId=getattr(file, "job_id", None),  # Get from building->job relationship
            createdAt=file.created_at,
            updatedAt=file.updated_at,
        )

    @staticmethod
    def to_application_file_response_dto(
        file: DomainFileResponseModel,
    ) -> ApplicationFileResponseDto:
        # DomainFileResponseModel has snake_case fields
        # Get job_id from the dynamically attached attribute (from building relationship)
        return ApplicationFileResponseDto(
            id=file.id,
            fileName=file.file_name,
            filePath=getattr(file, "file_path", None),
            jobId=getattr(file, "job_id", None),  # Get from building->job relationship
            contentType=file.content_type,
            type=getattr(file, "type", None),
            createdAt=getattr(file, "created_at", None),
            updatedAt=getattr(file, "updated_at", None),
        )

    @staticmethod
    def domain_dict_to_file_response_dto(
        domain_dict: Dict,
    ) -> ApplicationFileResponseDto:
        """Convert domain dictionary to file response DTO"""
        return ApplicationFileResponseDto(
            id=domain_dict["id"],
            fileName=domain_dict.get("file_name"),
            filePath=domain_dict.get("file_path"),
            contentType=domain_dict.get("content_type"),
            type=domain_dict.get("type"),
            createdAt=domain_dict.get("created_at"),
            updatedAt=domain_dict.get("updated_at"),
            deletedAt=domain_dict.get("deleted_at"),
        )

    @staticmethod
    def to_domain_model(request: ApplicationFileSaveDto) -> DomainFileSaveModel:

        return DomainFileSaveModel(
            id=request.id,
            file_name=request.fileName,
            file_path=request.filePath,
            content_type=request.contentType,
            type=request.type,
            job_id=request.jobId if hasattr(request, 'jobId') else None,
        )

    @staticmethod
    def to_domain_update_model(request: ApplicationFileUpdateDto) -> DomainFileUpdateModel:
        return DomainFileUpdateModel(
            id=request.id,
            file_name=request.fileName,
            file_path=request.filePath,
            content_type=request.contentType,
            type=request.type,
            job_id=request.jobId,
        )

    @staticmethod
    def to_domain(request: FileUploadRequestDTO) -> FileItem:
        """Convert upload request DTO to domain model."""
        return FileItem(
            id="",  # Will be generated in repository
            filename=request.filename,
            file_path=request.file_path or f"uploads/{request.filename}",
            content_type=request.content_type,
            created_at=datetime.now(),
        )

    @staticmethod
    def to_upload_response_dto(file_item: FileItem) -> FileUploadResponseDTO:
        """Convert domain model to upload response DTO."""
        return FileUploadResponseDTO(
            id=file_item.id,
            filename=file_item.filename,
            file_path=file_item.file_path,
            content_type=file_item.content_type,
        )

    @staticmethod
    def to_download_response_dto(file_item: FileItem) -> FileDownloadResponseDTO:
        """Convert domain model to download response DTO."""
        return FileDownloadResponseDTO(
            id=file_item.id,
            filename=file_item.filename,
            content_type=file_item.content_type,
        )

    @staticmethod
    def from_upload_save_dto(dto: FileUploadSaveDTO) -> FileItem:
        """Convert FileUploadSaveDTO to FileItem domain model."""
        from datetime import datetime

        return FileItem(
            id=dto.id,
            filename=dto.filename,
            file_path=dto.file_path,
            content_type=dto.content_type,
            created_at=datetime.now(),
        )

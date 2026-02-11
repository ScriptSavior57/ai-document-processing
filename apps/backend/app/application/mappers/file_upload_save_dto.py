from app.application.dtos.file.file_dtos import FileUploadSaveDTO
from app.domain.models.file import File  # or wherever your File model is


class FileMapper:
    # existing methods ...

    @staticmethod
    def from_upload_save_dto(dto: FileUploadSaveDTO) -> File:
        return File(
            file_id=dto.file_id,
            file_path=dto.file_path,
            file_name=dto.file_name,
            content_type=dto.content_type,
            size=dto.size,
            created_at=dto.created_at,
        )

from typing import List, Tuple

from app.domain.models.file_models import (
    DomainFileCreateModel,
    DomainFileGetPresignedURLModel,
    DomainFileResponseModel,
    DomainFileSaveModel,
    DomainFileUpdateModel,
)


class DomainFileServiceInterface:
    def get_file(self, file_id: str) -> DomainFileResponseModel:
        pass

    def get_files(
        self, job_id: str, limit: int, offset: int, search: str = None, deleted: bool = False
    ) -> Tuple[List[DomainFileResponseModel], int]:
        pass

    def get_presigned_url(self, request: DomainFileGetPresignedURLModel) -> str:
        pass

    def create_file(self, file: DomainFileCreateModel) -> DomainFileResponseModel:
        pass

    def save_file(self, file: DomainFileSaveModel) -> None:
        pass

    def save_files(self, files: List[DomainFileSaveModel], job_id: str) -> List[DomainFileResponseModel]:
        pass

    def update_file(
        self, file_id: str, file: DomainFileUpdateModel
    ) -> DomainFileResponseModel:
        pass

    def delete_file(self, file_id: str) -> None:
        pass

    def soft_delete_file(self, file_id: str) -> None:
        pass

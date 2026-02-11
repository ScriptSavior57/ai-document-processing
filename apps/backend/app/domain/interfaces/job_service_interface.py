from typing import List

from app.domain.models.job_models import (
    DomainJobCreateModel,
    DomainJobResponseModel,
    DomainJobUpdateModel,
)


class DomainJobServiceInterface:
    def get_job(self, job_id: str) -> DomainJobResponseModel:
        pass

    def get_jobs(self) -> List[DomainJobResponseModel]:
        pass

    def create_job(
        self, job: DomainJobCreateModel
    ) -> DomainJobResponseModel:
        pass

    def update_job(
        self, job_id: str, job: DomainJobUpdateModel
    ) -> DomainJobResponseModel:
        pass

    def delete_job(self, job_id: str) -> None:
        pass

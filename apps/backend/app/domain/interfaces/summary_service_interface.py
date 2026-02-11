from app.domain.models.summary_models import DomainSummaryResponseModel


class DomainSummaryServiceInterface:
    def get_summary(self, job_id: int) -> DomainSummaryResponseModel:
        pass

    def generate_summary(self, job_id: int) -> DomainSummaryResponseModel:
        pass

from app.domain.models.excel_models import (
    DomainExcelDownloadRequestModel,
    DomainExcelDownloadResponseModel,
)


class DomainExcelServiceInterface:
    def download_excel(
        self, request: DomainExcelDownloadRequestModel
    ) -> DomainExcelDownloadResponseModel:
        pass

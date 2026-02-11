from typing import List

from app.domain.models.notify_models import (
    DomainNotifyCreateModel,
    DomainNotifyResponseModel,
    DomainNotifyUpdateModel,
)


class DomainNotifyServiceInterface:
    def get_notify(self, notify_id: int) -> DomainNotifyResponseModel:
        pass

    def get_notifies(self) -> List[DomainNotifyResponseModel]:
        pass

    def create_notify(
        self, notify: DomainNotifyCreateModel
    ) -> DomainNotifyResponseModel:
        pass

    def update_notify(
        self, notify_id: int, notify: DomainNotifyUpdateModel
    ) -> DomainNotifyResponseModel:
        pass

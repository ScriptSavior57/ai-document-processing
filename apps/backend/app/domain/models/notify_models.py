from pydantic import BaseModel


class DomainNotifyCreateModel(BaseModel):
    title: str
    content: str


class DomainNotifyUpdateModel(BaseModel):
    id: int
    title: str
    content: str


class DomainNotifyResponseModel(BaseModel, DomainNotifyCreateModel):
    pass

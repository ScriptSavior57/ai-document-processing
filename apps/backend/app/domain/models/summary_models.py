from pydantic import BaseModel


class DomainSummaryResponseModel(BaseModel):
    summary: str

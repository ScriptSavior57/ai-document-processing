from pydantic import BaseModel

from app.shared.types.enums import JobUserType


class DomainJobUserModel(BaseModel):
    """Domain model for Job-User relation"""
    id: str
    job_id: str
    user_id: str
    type: JobUserType

    class Config:
        from_attributes = True

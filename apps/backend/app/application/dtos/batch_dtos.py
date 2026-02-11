import logging

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)



class Batch5StartRequest(BaseModel):
    job_id: str = Field(..., description="The ID of the job", example="aaf9ed74-a217-466e-9c3c-a8158593a930")
    generation_id: str = Field(..., description="The ID of the generation", example="1ba1545c-8e0e-4024-b414-0f91c3d083cf")

class Batch5StartResponse(BaseModel):
    job_id: str
    container: str
    status: str

class BatchStatusResponse(BaseModel):
    job_id: str
    status: str
    container: str

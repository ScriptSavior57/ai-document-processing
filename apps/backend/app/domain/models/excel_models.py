from pydantic import BaseModel


class DomainExcelDownloadRequestModel(BaseModel):
    job_id: int
    generation_id: int
    floor_id: int
    room_id: int
    equipment_id: int


class DomainExcelDownloadResponseModel(BaseModel):
    pass

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from pydantic import BaseModel, Field  # type: ignore

from .base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)

if TYPE_CHECKING:
    from .drawing_dtos import ApplicationDrawingResponseDto
    from .equipment_dtos import ApplicationEquipmentResponseDto
    from .floor_dtos import ApplicationFloorResponseDto
    from .job_dtos import ApplicationJobResponseDto
    from .room_dtos import ApplicationRoomResponseDto
    from .table_figure_dtos import ApplicationTableFigureResponseDto


class ApplicationGenerationCreateRequestDto(BaseModel):
    jobId: str = Field(
        ..., description="The UUID primary key of the jobs table"
    )


class ApplicationGenerationUpdateRequestDto(BaseModel):
    jobId: Optional[str] = Field(
        None, description="The UUID primary key of the jobs table"
    )


class ApplicationGenerationResponseDto(ApplicationBaseResponse):
    id: str
    jobId: str = Field(
        ..., description="The UUID primary key of the jobs table"
    )
    launched_at: Optional[datetime] = None
    batch_1_status: Optional[str] = None
    batch_1_updated_at: Optional[datetime] = None
    batch_2_status: Optional[str] = None
    batch_2_updated_at: Optional[datetime] = None
    batch_3_status: Optional[str] = None
    batch_3_updated_at: Optional[datetime] = None
    batch_4_status: Optional[str] = None
    batch_4_updated_at: Optional[datetime] = None
    batch_5_status: Optional[str] = None
    batch_5_updated_at: Optional[datetime] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    deletedAt: Optional[datetime] = None


class ApplicationGenerationFilterDto(BaseModel):
    jobId: Optional[str] = Field(
        None, description="The UUID primary key of the jobs table"
    )


class ApplicationGenerationPaginationDto(BaseModel):
    page: int = 1
    countPerPage: int = 10


class ApplicationGenerationListRequestDto(BaseModel):
    pagination: ApplicationGenerationPaginationDto = ApplicationGenerationPaginationDto()
    filter: Optional[ApplicationGenerationFilterDto] = None


class ApplicationGenerationPaginationResponseDto(
    ApplicationPaginationResponseDto[ApplicationGenerationResponseDto]
):
    """Standard pagination response for generations"""
    pass


class ApplicationGenerationExpandResponseDto(ApplicationGenerationResponseDto):
    job: Optional["ApplicationJobResponseDto"] = None
    floors: List["ApplicationFloorResponseDto"] = []
    drawings: List["ApplicationDrawingResponseDto"] = []
    rooms: List["ApplicationRoomResponseDto"] = []
    figures: List["ApplicationTableFigureResponseDto"] = []
    elements: List["ApplicationEquipmentResponseDto"] = []


# Import at the end to resolve forward references
from .drawing_dtos import ApplicationDrawingResponseDto  # noqa: E402
from .equipment_dtos import ApplicationEquipmentResponseDto  # noqa: E402
from .floor_dtos import ApplicationFloorResponseDto  # noqa: E402
from .job_dtos import ApplicationJobResponseDto  # noqa: E402
from .room_dtos import ApplicationRoomResponseDto  # noqa: E402
from .table_figure_dtos import ApplicationTableFigureResponseDto  # noqa: E402

# Rebuild the model
ApplicationGenerationExpandResponseDto.model_rebuild()

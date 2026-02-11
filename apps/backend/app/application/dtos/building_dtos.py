from typing import TYPE_CHECKING, List, Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.dto_helpers import field_str

from .base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)
from .dto_helpers import field_uuid

if TYPE_CHECKING:
    from .job_dtos import ApplicationJobSimpleResponseDto


class ApplicationBuildingCreateRequestDto(BaseModel):
    name: str = field_str("The name of building", "Building 1")
    jobIds: Optional[List[str]] = Field(
        default=None,
        example=[
            "uuid_of_36_characters_for_job_01",
            "uuid_of_36_characters_for_job_02",
        ],
        description="Optional list of associated job IDs (not required for building creation)",
    )

    class Config:
        populate_by_name = True


class ApplicationBuildingUpdateRequestDto(BaseModel):
    name: str = field_str("The name of building", "Building 1")
    jobIds: Optional[List[str]] = Field(
        default=None,
        example=[
            "uuid_of_36_characters_for_job_01",
            "uuid_of_36_characters_for_job_02",
        ],
        description="Optional list of associated job IDs",
    )

    class Config:
        populate_by_name = True


class ApplicationBuildingSimpleResponseDto(BaseModel):
    id: str = field_uuid("ID", ...)
    name: str = field_str("The name of building", "Building 1")

    class Config:
        populate_by_name = True


class ApplicationBuildingResponseDto(ApplicationBaseResponse):
    name: str = field_str("The name of building", "Building 1")

    class Config:
        populate_by_name = True


class ApplicationBuildingPaginationDto(BaseModel):
    """DTO for paginating buildings"""

    page: int = Field(1, ge=1, description="Page number, starting from 1")
    countPerPage: int = Field(10, ge=1, le=1000, description="Number of items per page")
    total: Optional[int] = None
    totalPages: Optional[int] = None

    class Config:
        populate_by_name = True


class ApplicationBuildingFilterDto(BaseModel):
    """DTO for filtering buildings"""

    name: Optional[str] = None
    jobId: Optional[str] = None

    class Config:
        populate_by_name = True


class ApplicationBuildingListRequestDto(BaseModel):
    """DTO for requesting a list of buildings with pagination and filtering"""

    pagination: ApplicationBuildingPaginationDto = Field(
        default_factory=ApplicationBuildingPaginationDto
    )
    filter: Optional[ApplicationBuildingFilterDto] = None
    sortBy: Optional[str] = Field(None, description="Sort by column. e.g. 'created_at:asc'")

    class Config:
        populate_by_name = True


# Forward references for expanded models
class ApplicationDrawingSimpleResponseDto(ApplicationBaseResponse):
    # id: str
    name: str=field_str("The name of drawing")
    type: str=field_str("The type of drawing")
    # createdAt: Optional[datetime] = None
    # updatedAt: Optional[datetime] = None

    class Config:
        populate_by_name = True


class ApplicationBuildingExpandResponseDto(ApplicationBuildingResponseDto):
    """Expanded building response with related entities"""

    jobs: List["ApplicationJobSimpleResponseDto"] = []
    # drawings: List[ApplicationDrawingSimpleResponseDto] = []

    class Config:
        populate_by_name = True


# Using the standardized ApplicationPaginationResponseDto
class ApplicationBuildingPaginatedResponseDto(
    ApplicationPaginationResponseDto[ApplicationBuildingExpandResponseDto]
):
    """DTO for returning a list of buildings with standardized pagination metadata"""

    class Config:
        populate_by_name = True


# Import at the end to resolve forward references after all classes are defined
from .job_dtos import ApplicationJobSimpleResponseDto  # noqa: E402

# Rebuild models to resolve forward references
ApplicationBuildingExpandResponseDto.model_rebuild()

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.dto_helpers import field_int, field_str, field_uuid
from app.shared.types.enums import JobStatus, JobUserType

from .base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)

if TYPE_CHECKING:
    from .building_dtos import ApplicationBuildingSimpleResponseDto
    from .user_dtos import ApplicationUserSimpleResponseDto


class GenerationStatus(str, Enum):
    """Status of generation for a job"""
    NOT_GENERATED = "not_generated"
    RUNNING = "running"
    SUCCESS = "success"
    FAIL = "fail"


class ApplicationJobCreateRequestDto(BaseModel):
    name: str = field_str("The name of the job", "Project 1", default=...)
    description: Optional[str] = field_str("Description of the job", example="Project description", default=None, min_length=0)
    yearBuilt: int = field_int("Project built year", 2025, default=..., ge=2000, le=2100)
    jvmClientCode: str = field_str("JVM client code", "CLIENT001", default=..., max_length=100)
    clientName: str = field_str("Client name", "Client Company", default=..., max_length=100)
    jobCode: str = field_str("Job code (alphanumeric, starts with z)", "z12345", default=..., max_length=100)
    pjcUserId: str = field_str("PJC User ID", example="uuid-here", default=...)

    class Config:
        populate_by_name = True


class ApplicationJobUpdateRequestDto(BaseModel):
    name: Optional[str] = field_str("The name of the job", "Project 1")
    summary: Optional[str] = field_str("Summary of the job", default=None, min_length=0)
    description: Optional[str] = field_str("Description of the job", default=None, min_length=0)
    yearBuilt: Optional[int] = field_int("Project built year", 2025, None, 2000, 2100)
    jvmClientCode: Optional[str] = field_str("JVM client code", max_length=100)
    clientName: Optional[str] = field_str("Client name", max_length=100)
    jobCode: Optional[str] = field_str("Job code", max_length=100)
    pjcUserId: Optional[str] = field_str("PJC User ID")

    class Config:
        populate_by_name = True


class ApplicationJobSimpleResponseDto(BaseModel):
    """Simple information of the job"""

    id: str = field_uuid("job")
    name: str = field_str("The name of the job", "Project 1")

    class Config:
        populate_by_name = True


class ApplicationJobResponseDto(ApplicationBaseResponse):
    """This is the response for the job endpoint."""

    name: str = field_str("The name of the job", "Project 1")
    description: Optional[str] = field_str("Description of the job", default=None, min_length=0)
    yearBuilt: Optional[int] = field_int("Project built year", 2025, None, 2000, 2100)
    status: JobStatus
    jvmClientCode: Optional[str] = field_str("JVM client code", default=None, min_length=0, max_length=100)
    clientName: Optional[str] = field_str("Client name", default=None, min_length=0, max_length=100)
    jobCode: Optional[str] = field_str("Job code", default=None, min_length=0, max_length=100)

    class Config:
        populate_by_name = True


class ApplicationJobExpandResponseDto(ApplicationJobResponseDto):
    generationStatus: Optional[GenerationStatus] = None
    generations: Optional[List["ApplicationGenerationResponseDto"]] = None

    class Config:
        populate_by_name = True


class ApplicationJobDetailedResponseDto(ApplicationJobResponseDto):
    """Detailed job response with counts and lists"""

    countOfDrawings: int = Field(0, description="Count of drawings")
    countOfTableFigures: int = Field(0, description="Count of table_figures")
    countOfFloors: int = Field(0, description="Count of floors")
    countOfRooms: int = Field(0, description="Count of rooms")
    countOfElements: int = Field(0, description="Count of elements")

    buildings: Optional[List["ApplicationBuildingSimpleResponseDto"]] = None
    users: Optional[List["ApplicationUserSimpleResponseDto"]] = None

    drawings: List[ApplicationJobSimpleResponseDto] = Field(default_factory=list, description="First 10 drawings")
    table_figures: List[ApplicationJobSimpleResponseDto] = Field(default_factory=list, description="First 10 table_figures")
    floors: List[ApplicationJobSimpleResponseDto] = Field(default_factory=list, description="First 10 floors")
    rooms: List[ApplicationJobSimpleResponseDto] = Field(default_factory=list, description="First 10 rooms")
    elements: List[ApplicationJobSimpleResponseDto] = Field(default_factory=list, description="First 10 elements")

    pjcUsers: List[str] = Field(default_factory=list, description="List of PJC user names")
    jobPjcUsers: List[str] = Field(default_factory=list, description="List of JOB_PJC user names")
    staffUsers: List[str] = Field(default_factory=list, description="List of STAFF user names")

    # User IDs for form population
    pjcUserIds: List[str] = Field(default_factory=list, description="List of PJC user IDs")
    jobPjcUserIds: List[str] = Field(default_factory=list, description="List of JOB_PJC user IDs")
    staffUserIds: List[str] = Field(default_factory=list, description="List of STAFF user IDs")

    currentUserRelationType: Optional[JobUserType] = Field(
        None,
        description="Current user's relation type for this job (PJC/JOB_PJC/STAFF)"
    )

    isJobPjc: bool = Field(
        False,
        description="Whether current user is a JOB_PJC for this job"
    )

    class Config:
        populate_by_name = True


class ApplicationJobFilterDto(BaseModel):
    """DTO for filtering jobs"""

    search: Optional[str] = Field(None, description="Search by name")
    expand: bool = Field(False, description="Include expanded data")
    deleted: bool = Field(False, description="Include soft-deleted jobs")

    class Config:
        populate_by_name = True


class ApplicationJobPaginationDto(BaseModel):
    """DTO for paginating jobs"""

    page: int = Field(1, ge=1, description="Page number, starting from 1")
    countPerPage: int = Field(1000, ge=1, le=5000, description="Number of items per page")

    class Config:
        populate_by_name = True


class ApplicationJobListRequestDto(BaseModel):
    """DTO for requesting a list of jobs with pagination and filtering"""

    pagination: ApplicationJobPaginationDto = Field(default_factory=ApplicationJobPaginationDto)
    filter: Optional[ApplicationJobFilterDto] = None

    class Config:
        populate_by_name = True


# Using the standardized ApplicationPaginationResponseDto
class ApplicationJobPaginatedResponseDto(
    ApplicationPaginationResponseDto[ApplicationJobExpandResponseDto]
):
    """Standardized paginated response for jobs with expand capability"""

    class Config:
        populate_by_name = True


# Analyze DTOs
class AnalyzeJobRequestDto(BaseModel):
    """Request DTO for job analysis"""
    generation_id: Optional[str] = Field(None, description="Generation ID for the analysis (will be generated if not provided)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata for analysis")


class AnalyzeJobResponseDto(BaseModel):
    """Response DTO for job analysis"""
    execution_arn: str = Field(..., description="Step Functions execution ARN")
    status: str = Field(..., description="Execution status (RUNNING, SUCCEEDED, FAILED)")
    start_date: datetime = Field(..., description="Execution start time")
    message: str = Field(..., description="Status message")


class ApplicationJobGenerationStatusResponseDto(BaseModel):
    """Response DTO for job generation status"""
    status: GenerationStatus = Field(
        ...,
        description="Current generation status computed from batch statuses"
    )


class DrawingTypeSummaryDto(BaseModel):
    """Summary counts for each drawing type"""
    design: int = Field(0, description="Count for design drawings")
    structure: int = Field(0, description="Count for structure drawings")
    electrical: int = Field(0, description="Count for electrical drawings")
    mechanical: int = Field(0, description="Count for mechanical drawings")
    other: int = Field(0, description="Count for other drawings")
    total: int = Field(0, description="Total count across all drawing types")


class ApplicationJobSummaryResponseDto(BaseModel):
    """Response DTO for job summary data"""
    job_name: str = Field(..., description="Job name")
    extraction_date: Optional[datetime] = Field(None, description="Date when extraction was completed")
    source_files: List[str] = Field(default_factory=list, description="List of source file names")
    source_files_by_type: Optional[Dict[str, List[str]]] = Field(None, description="Source files grouped by drawing type")
    buildings: List[str] = Field(default_factory=list, description="List of building names")

    # Entity counts by drawing type
    drawings: DrawingTypeSummaryDto = Field(default_factory=DrawingTypeSummaryDto)
    table_figures: DrawingTypeSummaryDto = Field(default_factory=DrawingTypeSummaryDto)
    floors: DrawingTypeSummaryDto = Field(default_factory=DrawingTypeSummaryDto)
    rooms: DrawingTypeSummaryDto = Field(default_factory=DrawingTypeSummaryDto)
    equipments: DrawingTypeSummaryDto = Field(default_factory=DrawingTypeSummaryDto)

    class Config:
        populate_by_name = True


class ApplicationJobSetupRequestDto(BaseModel):
    """Job Setup request DTO"""
    buildingIds: List[str] = Field(
        default=[],
        description="List of building IDs to associate with the job",
    )
    jobPjcUserIds: List[str] = Field(
        default=[],
        description="List of user IDs to associate with the job as JOB_PJC",
    )
    userIds: List[str] = Field(
        default=[],
        description="List of user IDs to associate with the job (assigned as STAFF type)",
    )

    class Config:
        from_attributes = True


# Import at the end to resolve forward references after all classes are defined
from .building_dtos import ApplicationBuildingSimpleResponseDto  # noqa: E402
from .generation_dtos import ApplicationGenerationResponseDto  # noqa: E402
from .user_dtos import ApplicationUserSimpleResponseDto  # noqa: E402

# Rebuild models to resolve forward references
ApplicationJobExpandResponseDto.model_rebuild()
ApplicationJobDetailedResponseDto.model_rebuild()

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.dto_helpers import field_uuid

from .base_response import ApplicationBaseResponse, ApplicationPaginationResponseDto

if TYPE_CHECKING:
    pass


class ApplicationTableFigureResponseDto(ApplicationBaseResponse):
    name: str
    extractedType: Optional[str] = Field(None, example="dummy_type")
    uploadedDrawingType: Optional[str] = Field(None, example="design")
    columns: Optional[list] = Field(None, alias="columns", example=['Number', 'Panel Name', 'Weight(kg)', 'Panel Height'])
    columnWithCode: Optional[str] = Field(None, example=None)
    records: Optional[list] = Field(None, alias="records", example=[])
    jobId: Optional[str] = Field(None, description="Job ID")
    generationId: Optional[str] = Field(None, description="Generation ID")


# Keep ApplicationTableFigureExpandResponseDto as alias for backward compatibility
# This ensures frontend and API consumers don't break
class ApplicationTableFigureExpandResponseDto(ApplicationTableFigureResponseDto):
    """Alias for ApplicationTableFigureResponseDto to maintain backward compatibility.

    Note: This DTO no longer provides expanded relationships as the expand
    functionality has been removed, but it maintains the same structure
    as ApplicationTableFigureResponseDto for API compatibility.
    """
    pass


class ApplicationTableFigureCreateRequestDto(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    columns: Optional[list] = Field(None, alias="columns", example=['Number', 'Panel Name', 'Weight(kg)', 'Panel Height'])
    columnWithCode: Optional[str] = Field(None, example=None)
    records: Optional[list] = Field(None, alias="records", example=[])
    jobId: Optional[str] = Field(None, description="Job ID")
    generationId: Optional[str] = Field(None, description="Generation ID")


class ApplicationTableFigureUpdateRequestDto(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    columns: Optional[list] = Field(None, alias="columns", example=['Number', 'Panel Name', 'Weight(kg)', 'Panel Height'])
    columnWithCode: Optional[str] = Field(None, example=None)
    records: Optional[list] = Field(None, alias="records", example=[])
    jobId: Optional[str] = Field(None, description="Job ID")
    generationId: Optional[str] = Field(None, description="Generation ID")


class ApplicationTableFigureFilterDto(BaseModel):
    """DTO for filtering table_figures"""

    search: Optional[str] = None
    jobId: Optional[str] = Field(None, description="Filter by job ID")
    deleted: Optional[bool] = Field(False, description="Whether to include deleted items")
    # Removed expand parameter as it's no longer used

    class Config:
        populate_by_name = True


# Removed ApplicationTableFigurePaginationDto and ApplicationTableFigureListRequestDto
# as they are not used in the API endpoints - pagination is handled via query parameters


# Using the standardized ApplicationPaginationResponseDto for table_figures
class ApplicationTableFigurePaginatedResponseDto(
    ApplicationPaginationResponseDto[ApplicationTableFigureExpandResponseDto]
):
    """DTO for returning a list of table_figures with standardized pagination metadata"""

    class Config:
        populate_by_name = True


class ApplicationTableFigureExportResponseDto(BaseModel):
    """Response DTO for table_figure export"""
    job_id: str = field_uuid("Job ID")
    total_count: int = Field(..., description="Total number of table_figures exported")
    table_figures: List[ApplicationTableFigureResponseDto] = Field(..., description="List of exported table_figures")
    exported_at: datetime = Field(..., description="Timestamp when export was performed")

    class Config:
        populate_by_name = True

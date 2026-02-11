from typing import TYPE_CHECKING, List, Optional

from pydantic import BaseModel  # type: ignore

from app.application.dtos.dto_helpers import field_str, field_uuid
from app.shared.types.enums import DrawingTypeEnum

from .base_response import ApplicationBaseResponse, ApplicationPaginationResponseDto

if TYPE_CHECKING:
    from .drawing_dtos import ApplicationDrawingResponseDto
    from .equipment_dtos import ApplicationEquipmentResponseDto
    from .floor_dtos import ApplicationFloorResponseDto
    from .job_dtos import ApplicationJobResponseDto
    from .room_dtos import ApplicationRoomResponseDto
    from .table_figure_dtos import ApplicationTableFigureResponseDto


class ApplicationFileUploadDto(BaseModel):
    jobId: str = field_uuid("The ID of the job", "job_1")

class ApplicationFileSaveDto(BaseModel):
    id: str = field_uuid("file")
    fileName: str = field_str("The Name of the File", "File 1", ...)
    filePath: str = field_str("The path of the file", "/path/to/file", ...)
    contentType: str = field_str("The content type of the file", "application/pdf")
    type: Optional[DrawingTypeEnum] = None
    jobId: Optional[str] = field_uuid("The ID of the job", "job_1")

class ApplicationFileUpdateDto(BaseModel):
    id: str = field_uuid("file")
    fileName: Optional[str] = None
    filePath: Optional[str] = None
    contentType: Optional[str] = None
    type: Optional[DrawingTypeEnum] = None
    jobId: Optional[str] = None


class ApplicationFileResponseDto(ApplicationBaseResponse):
    id: str = field_uuid("file")
    fileName: str = field_str("The Name of the File", "File 1", ...)
    filePath: str = field_str("The path of the file", "/path/to/file", ...)
    contentType: Optional[str] = field_str("Content type", "application/pdf")
    type: Optional[DrawingTypeEnum] = None
    jobId: Optional[str] = field_uuid("The ID of the job", "job_1")


class ApplicationFileExpandResponseDto(ApplicationFileResponseDto):
    job: Optional[List["ApplicationJobResponseDto"]] = []
    drawings: Optional[List["ApplicationDrawingResponseDto"]] = []
    figures: Optional[List["ApplicationTableFigureResponseDto"]] = []
    elements: Optional[List["ApplicationEquipmentResponseDto"]] = []
    rooms: Optional[List["ApplicationRoomResponseDto"]] = []
    floors: Optional[List["ApplicationFloorResponseDto"]] = []
    drawings: Optional[List["ApplicationDrawingResponseDto"]] = []


class ApplicationFilePaginationResponseDto(ApplicationPaginationResponseDto):
    items: List[ApplicationFileExpandResponseDto]


class FileUploadSaveDTO(BaseModel):
    """DTO for saving file upload metadata."""

    id: str = field_str("The ID of the file", "file_1", ...)
    filename: str = field_str("The Name of the File", "File 1", ...)
    file_path: str = field_str("The path of the file", "/path/to/file", ...)
    content_type: str = field_str("The content type of the file", "application/pdf")


# Import at the end to resolve forward references
from .drawing_dtos import ApplicationDrawingResponseDto  # noqa: E402  # noqa: E402
from .equipment_dtos import ApplicationEquipmentResponseDto  # noqa: E402
from .floor_dtos import ApplicationFloorResponseDto  # noqa: E402
from .job_dtos import ApplicationJobResponseDto  # noqa: E402
from .room_dtos import ApplicationRoomResponseDto  # noqa: E402
from .table_figure_dtos import ApplicationTableFigureResponseDto  # noqa: E402

# Rebuild the model
ApplicationFileExpandResponseDto.model_rebuild()

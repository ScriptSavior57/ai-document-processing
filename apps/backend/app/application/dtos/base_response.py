from datetime import datetime
from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel  # type: ignore

from app.application.dtos.dto_helpers import (
    field_date,
    field_int,
    field_uuid,
)

T = TypeVar("T")


class MessageDto(BaseModel):
    code: Optional[str] = None
    message: str


class ApplicationBaseResponse(BaseModel):
    """Base response format for entity"""

    id: str = field_uuid("ID", ...)
    createdAt: datetime = field_date("Created datetime", ...)
    updatedAt: datetime = field_date("Updated datetime", ...)
    deletedAt: Optional[datetime] = field_date("Deleted datetime")



class ApplicationBaseResponseDto(BaseModel, Generic[T]):
    """
    DEPRECATED: Use Generic[T] instead
    Base response dto format for data
    """

    data: Optional[T] = None
    messages: List[MessageDto] = []
    success: bool = True


class ApplicationPaginationMetaDto(BaseModel):
    """Metadata for pagination responses"""

    page: int = field_int("The current page number", 1, ..., 1)
    countPerPage: int = field_int("Rows count per page", 10, ..., 1)
    totalPages: int = field_int("Total pages count", 0, None, 0)
    totalCount: int = field_int("Total rows count", 0, None, 0)


class ApplicationPaginationResponseDto(BaseModel, Generic[T]):
    """
    Standard pagination response with metadata and items.

    This is a generic class that can be used with any item type.
    Concrete implementations should extend this class with a specific type parameter.
    """

    meta: ApplicationPaginationMetaDto
    items: List[T]


# example
# class ApplicationPaginationResponseDto(BaseModel):
#     meta: ApplicationPaginationMetaDto
#     data: List[T]


class SuccessResponseDto(BaseModel):
    """DTO for Success Response"""
    code: str
    messages: List[MessageDto]
    success: bool = True


class ErrorResponseDto(BaseModel):
    """DTO for Error Response"""
    code: str
    messages: List[MessageDto]

# example
# return JSONResponse(
#     status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#     content=ErrorResponseDto(
#         code="\500",
#         messages=[MessageDto(message="Internal server error")]
#     ).dict()
# )

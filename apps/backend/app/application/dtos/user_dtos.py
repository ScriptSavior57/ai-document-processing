from typing import List, Optional, Union

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.dto_helpers import field_str
from app.shared.types.enums import UserRole

from .base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)

# if TYPE_CHECKING:
#     from .project_dtos import ApplicationProjectSimpleResponseDto


class ApplicationUserCreateRequestDto(BaseModel):
    firstName: str = field_str("First name", "John", ..., 2)
    lastName: str = field_str("Last name", "John", ..., 2)
    emailAddress: str = field_str("Email address", "example@email.com", ..., 5)
    password: str = field_str("Password for login", "PassW@rd", ..., 6)
    role: UserRole
    jobIds: List[str] = Field(default=[], description="Optional list of job IDs the user belongs to")


# Alternative DTOs for cleaner API design (optional)
class ApplicationEditorCreateRequestDto(BaseModel):
    """DTO specifically for creating Editor users (no folderIds field)"""
    firstName: str = field_str("First name", "John", ..., 2)
    lastName: str = field_str("Last name", "John", ..., 2)
    emailAddress: str = field_str("Email address", "example@email.com", ..., 5)
    password: str = field_str("Password for login", "PassW@rd", ..., 6)
    jobIds: List[str] = Field(..., description="List of job IDs the user belongs to (must be existing job IDs)")


class ApplicationManagerCreateRequestDto(BaseModel):
    """DTO specifically for creating Manager users"""
    firstName: str = field_str("First name", "John", ..., 2)
    lastName: str = field_str("Last name", "John", ..., 2)
    emailAddress: str = field_str("Email address", "example@email.com", ..., 5)
    password: str = field_str("Password for login", "PassW@rd", ..., 6)


class ApplicationUserUpdateRequestDto(BaseModel):
    firstName: Optional[str] = field_str("First name", "John", None, 2)
    lastName: Optional[str] = field_str("Last name", "John", None, 2)
    emailAddress: Optional[str] = field_str("Email address", "example@email.com", None, 5)
    password: Optional[str] = field_str("Password for login", "PassW@rd", None, 6)
    role: Optional[UserRole] = None
    jobIds: Optional[List[str]] = Field(None, description="List of job IDs the user belongs to (must be existing job IDs)")


class ApplicationUserSimpleResponseDto(BaseModel):
    """Simple user response with minimal information"""
    id: str
    firstName: str
    lastName: str
    emailAddress: str

    class Config:
        populate_by_name = True


class ApplicationUserResponseDto(ApplicationBaseResponse):
    firstName: str
    lastName: str
    emailAddress: str
    role: UserRole
    jobIds: List[str] = []


class ApplicationUserExpandResponseDto(ApplicationUserResponseDto):
    jobs: List["ApplicationJobSimpleResponseDto"] = []


# Import at the end to resolve forward references
from .job_dtos import ApplicationJobSimpleResponseDto  # noqa: E402

# Rebuild the model
ApplicationUserExpandResponseDto.model_rebuild()


class ApplicationUserPaginationResponseDto(
    ApplicationPaginationResponseDto[Union[ApplicationUserResponseDto, ApplicationUserExpandResponseDto]]
):
    """Pagination response for users that supports both regular and expanded responses"""

    pass

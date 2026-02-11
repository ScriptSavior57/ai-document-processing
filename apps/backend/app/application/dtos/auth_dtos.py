from pydantic import BaseModel  # type: ignore

from app.application.dtos.dto_helpers import field_str
from app.application.dtos.user_dtos import ApplicationUserResponseDto
from app.shared.types.enums import UserRole


# Add LoginRequest DTO
class ApplicationAuthLoginRequestDto(BaseModel):
    """DTO for Login Request"""

    email: str = field_str("Your email address", "admin@test.jp", ..., 2, 100)
    password: str = field_str("Password for login", "Example@123", ..., 6)


# Add LoginResponse DTO
class ApplicationAuthLoginResponseDto(BaseModel):
    """DTO for Login Response"""

    tokenType: str = "Bearer"
    accessToken: str = field_str(
        "Your session access token",
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        ...,
        2,
        1500,
    )
    user: ApplicationUserResponseDto


# If you need a separate DTO for registration
class ApplicationAuthRegisterRequestDto(BaseModel):
    """DTO for Register Request"""

    firstName: str = field_str("The first name of the user", "John", ..., 2)
    lastName: str = field_str("The last name of the user", "Doe", ..., 2)
    emailAddress: str = field_str("The email address", "example@email.com", ..., 2)
    password: str = field_str("Password for login", "PassW@rd", ..., 6)
    role: UserRole = UserRole.EDITOR


class ApplicationAuthChangePaswordRequestDto(BaseModel):
    """DTO for change password Request"""

    currentPassword: str = field_str(
        "Your current password",
        "your-current-password",
        ...,
        6,
        100,
    )
    newPassword: str = field_str(
        "Your new password",
        "your-new-password",
        ...,
        6,
        100,
    )

from pydantic import BaseModel  # type: ignore


class FilePresignedUrlResponseDTO(BaseModel):
    """DTO for file upload presigned URL response."""

    presigned_url: str
    file_name: str
    category: str

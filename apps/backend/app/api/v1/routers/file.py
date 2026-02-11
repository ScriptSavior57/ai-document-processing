import logging
import urllib.parse
from datetime import datetime
from typing import Dict, List, Optional

from dotenv import load_dotenv  # type: ignore
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from fastapi.responses import (
    JSONResponse,
    StreamingResponse,  # type: ignore
)
from pydantic import BaseModel

from app.api.v1.middlewares.auth_middleware import (
    require_admin_or_manager,
    require_roles,
)
from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.file_dtos import (
    ApplicationFileExpandResponseDto,
    ApplicationFilePaginationResponseDto,
    ApplicationFileResponseDto,
    ApplicationFileUpdateDto,
)
from app.application.mappers.file_mapper import FileMapper
from app.application.services.file_service_impl import ApplicationFileServiceImpl
from app.core.config import get_config
from app.core.dependencies import getFileService
from app.infrastructure.external.step_function_client import StepFunctionClient
from app.infrastructure.storage.aws_s3_storage_impl import AWSS3StorageImpl
from app.shared.types.enums import DrawingTypeEnum, UserRole

load_dotenv()  # This loads variables from .env into os.environ


# Define FilePresignedUrlResponseDTO for the get_presigned_url endpoint
class FilePresignedUrlResponseDTO(BaseModel):
    url: str


# Define response model for multiple file uploads
class MultiFileResponseDTO(BaseModel):
    message: str
    files: List[Dict[str, str]]


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Files"])


# Upload endpoint
@router.post(
    "/upload/building/{buildingId}",
    response_model=List[ApplicationFileResponseDto],
    summary="Upload files to a building",
    description="Upload PDF files to a specific building with optional type specification and job association",
    responses={
        200: {"description": "Files uploaded successfully"},
        400: {"description": "Invalid file format or no files provided"},
        401: {"description": "Authentication required"},
        403: {"description": "Insufficient permissions (Manager role required)"}
    }
)
async def upload_files(
    buildingId: str,
    files: List[UploadFile] = File(..., description="PDF files to upload"),
    type: Optional[DrawingTypeEnum] = Form(DrawingTypeEnum.design, description="Type of files being uploaded. Defaults to 'design'"),
    job_id: Optional[str] = Query(None, description="Optional job ID for correct metadata.json generation. If provided, this job_id will be used instead of looking up from building relations."),
    user=Depends(require_roles(UserRole.MANAGER, UserRole.EDITOR)),
    file_service: ApplicationFileServiceImpl = Depends(getFileService),
):
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    if not files or len(files) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="FILE_ERROR",
                messages=[MessageDto(message="No files provided")]
            ).dict(),
        )

    valid_files: List[UploadFile] = []
    for file in files:
        if file.content_type == "application/pdf":
            await file.seek(0)  # reset pointer so the file can be read later

            first_bytes = await file.read(5)
            if first_bytes == b"%PDF-":
                valid_files.append(file)

    # Updated to use new S3 structure without date
    aws_s3_storage_impl = AWSS3StorageImpl()
    # Use job_id if provided, otherwise fall back to buildingId for backward compatibility
    s3_job_id = job_id if job_id else buildingId
    uploaded_files = await aws_s3_storage_impl.upload_files(s3_job_id, valid_files, type)
    application_files = FileMapper.to_application_file_save_dto(uploaded_files)

    # Save files associated with building and job
    saved_files = file_service.save_files(application_files, buildingId, job_id)
    return saved_files


# Download endpoint
@router.get("/download/{id}")
async def download_file(id: str, file_service: ApplicationFileServiceImpl = Depends(getFileService)):
    try:
        # Use injected service
        file = file_service.get_file(id)

        aws_s3_storage_impl = AWSS3StorageImpl()
        file_stream = await aws_s3_storage_impl.download_file(file.filePath)

        # Ensure we're at the beginning of the stream
        file_stream.seek(0)

        # Get the file size for Content-Length header
        file_stream.seek(0, 2)  # Seek to end
        file_size = file_stream.tell()
        file_stream.seek(0)  # Seek back to beginning

        # Use the global helper function to encode filename properly
        content_disposition = encode_filename_for_header(file.fileName)

        # Enhanced headers for better download experience
        headers = {
            "Content-Disposition": content_disposition,
            "Content-Length": str(file_size),
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "X-Content-Type-Options": "nosniff",
        }

        return StreamingResponse(
            file_stream,
            media_type=file.contentType or "application/octet-stream",
            headers=headers,
        )

    except Exception as e:
        logger.error(f"Error in download_file: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=404, detail=f"Failed to download file: {str(e)}"
        )


@router.get(
    "",
    response_model=ApplicationFilePaginationResponseDto,
)
async def get_files(
    building_id: str = Query(..., description="Filter files by building ID"),
    page: int = Query(1, ge=1),
    countPerPage: int = Query(10, ge=1),
    search: str = Query(None, description="Search for files by name"),
    deleted: bool = Query(False, description="Include deleted files"),
    expand: bool = Query(False, description="Expand relationships"),
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER)),
    file_service: ApplicationFileServiceImpl = Depends(getFileService),
):
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    # Use injected service
    paginated_response, total_count = file_service.get_files(
        building_id=building_id,
        page=page,
        countPerPage=countPerPage,
        search=search,
        deleted=deleted,
        expand=expand,
    )


    try:
        # Return a list with our mock file
        return ApplicationFilePaginationResponseDto(
            meta=ApplicationPaginationMetaDto(
                page=page,
                countPerPage=countPerPage,
                totalPages=(total_count + countPerPage - 1) // countPerPage,
                totalCount=total_count,
            ),
            items=paginated_response,
        )

    except Exception as e:
        logger.error(f"Error retrieving files: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(
            e,
            (
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                AssertionError,
                ModuleNotFoundError,
                ImportError,
                OSError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FILE_ERROR",
                    messages=[MessageDto(message=f"Error retrieving files: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FILE_ERROR",
                messages=[MessageDto(message=f"Error retrieving files: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{file_id}",
    response_model=ApplicationFileExpandResponseDto,
    deprecated=True,
    summary="Deprecated endpoint",
    description="This endpoint is deprecated. We will not use this endpoint anymore."
)
async def get_file(
    file_id: str,
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER)),
    file_service: ApplicationFileServiceImpl = Depends(getFileService),
):
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        file = file_service.get_file(file_id)

        # Return data directly
        return file
    except Exception as e:
        logger.error(f"Error retrieving file: {str(e)}")
        # Handle different error types
        if isinstance(
            e,
            (
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                AssertionError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FILE_ERROR",
                    messages=[MessageDto(message=f"Error retrieving file: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FILE_ERROR",
                messages=[MessageDto(message=f"Error retrieving file: {str(e)}")]
            ).dict(),
        )

@router.patch(
    "/{id}",
    response_model=ApplicationFileResponseDto,
    summary="update file content or metadata",
    description="Update file content by uploading a new file or update metadata only (fileName, type) while keeping the same file"
)
async def update_file(
    id: str,
    file: Optional[UploadFile] = File(None),
    fileName: Optional[str] = Form(None),
    type: Optional[DrawingTypeEnum] = Form(None),
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER)),
    file_service: ApplicationFileServiceImpl = Depends(getFileService),
):
    """Update file content by uploading a new file or update metadata only."""
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    # Validate that at least one parameter is provided for update
    if file is None and fileName is None and type is None:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="FILE_ERROR",
                messages=[MessageDto(message="At least one field must be provided for update (file, fileName, or type)")]
            ).dict(),
        )

    # If file is provided, validate file type
    if file is not None:
        if file.content_type != "application/pdf":
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FILE_ERROR",
                    messages=[MessageDto(message="Only PDF files are allowed")]
                ).dict(),
            )

        await file.seek(0)
        first_bytes = await file.read(5)
        if first_bytes != b"%PDF-":
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FILE_ERROR",
                    messages=[MessageDto(message="Invalid PDF file")]
                ).dict(),
            )

    try:
        # Use injected service
        existing_file = file_service.get_file(id)

        # Initialize update fields with existing values
        new_file_path = existing_file.filePath
        new_file_name = fileName if fileName is not None else existing_file.fileName
        new_content_type = existing_file.contentType
        new_type = type if type is not None else existing_file.type

        # If a new file is uploaded, handle file upload
        if file is not None:
            # Upload new file content to storage using new structure
            aws_s3_storage_impl = AWSS3StorageImpl()

            uploaded_files = await aws_s3_storage_impl.upload_files(
                existing_file.jobId,
                [file],
                new_type  # Pass the determined type to the upload function
            )

            if not uploaded_files:
                raise Exception("Failed to upload new file content")

            # Update file path and use uploaded file's content type and name if not explicitly provided
            new_file_path = uploaded_files[0].file_path
            if fileName is None:
                new_file_name = file.filename or existing_file.fileName
            new_content_type = file.content_type

        # Create update DTO with all fields (updated or preserved)
        update_dto = ApplicationFileUpdateDto(
            id=id,
            fileName=new_file_name,
            filePath=new_file_path,
            contentType=new_content_type,
            type=new_type,
            jobId=None  # Don't update job_id to avoid constraint issues
        )

        updated_file = file_service.update_file(id, update_dto)
        return updated_file

    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="FILE_404",
                messages=[MessageDto(message=f"File not found: {str(e)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating file: {str(e)}")

        # Handle foreign key constraint errors specifically
        error_message = str(e).lower()
        if "foreign key constraint" in error_message or "integrity" in error_message:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(message="Cannot update file: Invalid job reference. Please provide a valid job_id.")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FILE_ERROR",
                messages=[MessageDto(message=f"Error updating file: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{id}",
    response_model=None,
    status_code=status.HTTP_200_OK,
)
async def delete_file(
    id: str,
    user=Depends(require_roles(UserRole.MANAGER, UserRole.EDITOR)),
    file_service: ApplicationFileServiceImpl = Depends(getFileService),
):
    """Delete a file by ID (soft delete).

    This is the standard REST DELETE operation that performs a soft delete
    (sets the deleted_at timestamp instead of removing the record).
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Call the soft delete method instead of hard delete - using injected service
        file_service.delete_file(id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error deleting file: {str(e)}")
        # Handle error message based on content
        error_message = str(e).lower()

        if "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="FILE_404",
                    messages=[MessageDto(
                        message=f"File not found: {str(e)}"
                    )]
                ).dict(),
            )

        if "foreign key" in error_message or "constraint" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot delete file: {str(e)}"
                    )]
                ).dict(),
            )

        # Handle a wider range of errors
        if isinstance(
            e,
            (
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                OSError,
                FileNotFoundError,
                PermissionError,
                IsADirectoryError,
                IOError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FILE_ERROR",
                    messages=[MessageDto(message=f"Error deleting file: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FILE_ERROR",
                messages=[MessageDto(message=f"Error deleting file: {str(e)}")]
            ).dict(),
        )


@router.post(
    "/{id}/soft-delete",
    response_model=None,
)
async def soft_delete_file(
    id: str,
    user=Depends(require_roles(UserRole.MANAGER, UserRole.EDITOR)),
    file_service: ApplicationFileServiceImpl = Depends(getFileService),
):
    """Soft delete a file by setting deleted_at."""
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Call the file service to soft delete the file - using injected service
        file_service.soft_delete_file(id)

        # Return success message
        return None
    except Exception as e:
        logger.error(f"Error soft deleting file: {str(e)}")
        # Handle a wider range of errors
        if isinstance(
            e,
            (
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                OSError,
                FileNotFoundError,
                PermissionError,
                IsADirectoryError,
                IOError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FILE_ERROR",
                    messages=[MessageDto(message=f"Error soft deleting file: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FILE_ERROR",
                messages=[MessageDto(message=f"Error soft deleting file: {str(e)}")]
            ).dict(),
        )


# Manual Step Function Trigger endpoint
@router.post(
    "/trigger-step-function/{jobId}",
    summary="Manually trigger step function for a job",
    description="Manually trigger step function processing for a specific job with generation tracking",
    responses={
        200: {"description": "Step function triggered successfully"},
        400: {"description": "Invalid job ID or step function trigger failed"},
        401: {"description": "Authentication required"},
        403: {"description": "Insufficient permissions (Manager role required)"}
    }
)
async def trigger_step_function(
    jobId: str,
    user=Depends(require_admin_or_manager()),
    file_service: ApplicationFileServiceImpl = Depends(getFileService),
):
    """Manually trigger step function for file processing with generation tracking."""
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get or create generation for the job
        try:
            from app.infrastructure.repositories.generation_repository_impl import (
                GenerationRepositoryImpl,
            )
            # Use the same session from file service to avoid multiple connections
            generation_repository = GenerationRepositoryImpl(file_service._db_session)
            generation = generation_repository.get_generation_by_job_id(jobId)
            generation_id = generation.id
        except Exception as e:
            logger.error(f"Failed to get/create generation for job {jobId}: {str(e)}")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(message=f"Failed to get/create generation: {str(e)}")]
                ).dict(),
            )

        # Get file count for the job (for informational purposes) - using injected service
        files, total_count = file_service.get_files(
            job_id=jobId,
            page=1,
            countPerPage=1,
            deleted=False
        )

        # Initialize step function client
        step_function_client = StepFunctionClient()

        # Prepare payload for step function with job_id and generation_id
        payload = {
            "job_id": jobId,
            "generation_id": generation_id,
            "trigger_type": "manual_trigger",
            "timestamp": datetime.now().isoformat(),
            "triggered_by": getattr(user, 'id', 'unknown')  # Include user info if available
        }

        # Generate unique execution name
        execution_name = f"manual-trigger-{jobId}-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}"

        # Get Step Function ARN from configuration
        config = get_config()
        state_machine_arn = config.aws.step_function_arn

        # For local development, provide LocalStack default if not configured
        if not state_machine_arn and config.environment == "local":
            state_machine_arn = "file-processing-pipeline"  # LocalStack will construct full ARN
            logger.info(f"Using default LocalStack step function: {state_machine_arn}")

        if not state_machine_arn:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="STEP_FUNCTION_ERROR",
                    messages=[MessageDto(message="Step function ARN not configured")]
                ).dict(),
            )

        # Trigger the step function
        try:
            logger.info(f"Attempting to start step function execution with ARN: {state_machine_arn}")
            response = step_function_client.start_execution(
                state_machine_arn=state_machine_arn,
                input_data=payload,
                execution_name=execution_name
            )

            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "Step function triggered successfully",
                    "execution_arn": response.get("executionArn"),
                    "execution_name": execution_name,
                    "job_id": jobId,
                    "generation_id": generation_id,
                    "file_count": total_count
                }
            )
        except Exception as step_function_error:
            error_message = str(step_function_error)
            logger.warning(f"Step function execution failed: {error_message}")

            # Check if it's a local development environment issue
            is_local_error = (
                "Service 'stepfunctions' is not enabled" in error_message or
                "SERVICES" in error_message or
                "StateMachineDoesNotExist" in error_message or
                "000000000000" in error_message or  # LocalStack default account ID
                config.environment == "local"  # Force local handling for any step function error in local env
            )

            if is_local_error:
                logger.info("Treating as local development environment - skipping step function execution")
                return JSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "message": "Step function trigger skipped (local development environment)",
                        "execution_arn": None,
                        "execution_name": execution_name,
                        "job_id": jobId,
                        "generation_id": generation_id,
                        "file_count": total_count,
                        "note": "Step Functions service not enabled in local environment",
                        "debug_error": error_message  # Add for debugging
                    }
                )
            else:
                # Actual Step Function configuration or execution error - re-raise to be caught by outer handler
                logger.error(f"Production step function error: {error_message}")
                raise step_function_error

    except Exception as e:
        logger.error(f"Failed to trigger step function for job {jobId}: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="STEP_FUNCTION_ERROR",
                messages=[MessageDto(message=f"Failed to trigger step function: {str(e)}")]
            ).dict(),
        )


def encode_filename_for_header(filename: str) -> str:
    """
    Encode filename for HTTP Content-Disposition header.
    Handles Unicode characters using RFC 5987 encoding.
    Uses 'attachment' disposition to force download.

    Args:
        filename: The filename to encode

    Returns:
        str: Properly encoded Content-Disposition header value
    """
    # Handle edge cases
    if not filename:
        filename = "download"

    # Remove any potentially problematic characters for headers
    # Keep only safe characters and Unicode
    safe_filename = "".join(c for c in filename if c.isprintable() or ord(c) > 127)
    if not safe_filename:
        safe_filename = "download"

    try:
        # First try ASCII encoding (fastest for ASCII-only filenames)
        safe_filename.encode('ascii')
        # Escape quotes in ASCII filenames
        escaped_filename = safe_filename.replace('"', '\\"')
        return f'attachment; filename="{escaped_filename}"'
    except UnicodeEncodeError:
        # If filename contains non-ASCII characters, use RFC 5987 encoding
        encoded_filename = urllib.parse.quote(safe_filename, safe='')
        return f"attachment; filename*=UTF-8''{encoded_filename}"


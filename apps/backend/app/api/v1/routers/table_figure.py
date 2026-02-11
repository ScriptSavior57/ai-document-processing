import logging

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_job_access, require_roles
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.table_figure_dtos import (
    ApplicationTableFigureCreateRequestDto,
    ApplicationTableFigureExpandResponseDto,
    ApplicationTableFigureExportResponseDto,
    ApplicationTableFigurePaginatedResponseDto,
    ApplicationTableFigureResponseDto,
    ApplicationTableFigureUpdateRequestDto,
)
from app.application.services.table_figure_service_impl import (
    ApplicationTableFigureServiceImpl,
)
from app.core.dependencies import getTableFigureService
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["TableFigures"])


@router.get(
    "",
    response_model=ApplicationTableFigurePaginatedResponseDto,
    summary="Get all table_figures with pagination",
    description="Returns a paginated list of table_figures. Requires MANAGER role.",
)
def get_table_figures(
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=5000, description="Number of items per page"),
    search: str = Query(None, description="Search by table_figure name"),
    jobId: str = Query(None, description="Filter by job ID (not used in new structure)"),
    generationId: str = Query(None, description="Filter by generation ID (not used in new structure)"),
    deleted: bool = Query(False, description="Include deleted table_figures"),
    expand: bool = Query(False, description="Expand relationships"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    table_figure_service: ApplicationTableFigureServiceImpl = Depends(getTableFigureService),
):
    # If user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        result = table_figure_service.get_table_figures(
            page=page,
            countPerPage=countPerPage,
            search=search,
            jobId=jobId,
            generationId=generationId,
            deleted=deleted,
            expand=expand
        )

        # Return data directly
        return result
    except Exception as e:
        logger.error(f"Error retrieving table_figures: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                       IndexError, NameError, UnboundLocalError, RuntimeError,
                       AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving table_figures: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving table_figures: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/export",
    response_model=ApplicationTableFigureExportResponseDto,
    summary="Export all table_figures for a job",
    description="Export all table_figures data for a specific job. Requires appropriate role access.",
)
def export_table_figures(
    jobId: str = Query(..., description="Job ID to export table_figures for"),
    user=Depends(require_job_access("jobId")),
    table_figure_service: ApplicationTableFigureServiceImpl = Depends(getTableFigureService),
):
    """Export all table_figures for a specific job"""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        # Export table_figures using the application service
        result = table_figure_service.export_table_figures_by_job_id(jobId)
        return result

    except ValueError as e:
        logger.error(f"Error exporting table_figures for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="JOB_404",
                messages=[MessageDto(message=f"Job with ID {jobId} not found or no table_figures available")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error exporting table_figures for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_EXPORT_ERROR",
                messages=[MessageDto(message=f"Error exporting table_figures: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{id}",
    response_model=ApplicationTableFigureExpandResponseDto,
    summary="Get table_figure by ID",
    description="Returns a table_figure. Requires MANAGER role.",
)
def get_table_figure(
    id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    table_figure_service: ApplicationTableFigureServiceImpl = Depends(getTableFigureService),
):
    # If user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        result = table_figure_service.get_table_figure(id)

        # Return data directly
        return result
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_404",
                messages=[MessageDto(
                    message=f"TableFigure not found: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving table_figure: {str(e)}")
        # Handle different error types
        if isinstance(e, (TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving table_figure: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving table_figure: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationTableFigureResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new table_figure",
    description="Creates a new table_figure. Requires MANAGER role.",
)
def create_table_figure(
    payload: ApplicationTableFigureCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    table_figure_service: ApplicationTableFigureServiceImpl = Depends(getTableFigureService),
):
    # If user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        result = table_figure_service.create_table_figure(payload)

        # Return data directly
        return result
    except Exception as e:
        logger.error(f"Error creating figure: {str(e)}")
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, ImportError,
                        ModuleNotFoundError, RuntimeError, RecursionError,
                        ArithmeticError, ZeroDivisionError, OverflowError,
                        FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_ERROR",
                    messages=[MessageDto(
                        message=f"Error creating figure: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_ERROR",
                messages=[MessageDto(
                    message=f"Error creating figure: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{id}",
    response_model=ApplicationTableFigureResponseDto,
    summary="Update a table_figure",
    description="Updates an existing table_figure. Requires MANAGER role.",
)
def update_table_figure(
    id: str,
    payload: ApplicationTableFigureUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    table_figure_service: ApplicationTableFigureServiceImpl = Depends(getTableFigureService),
):
    """Partially update an existing table_figure."""
    # If user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        result = table_figure_service.update_table_figure(id, payload)

        # Return data directly
        return result
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_404",
                messages=[MessageDto(
                    message=f"TableFigure not found: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating figure: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, RecursionError,
                        ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_ERROR",
                    messages=[MessageDto(
                        message=f"Error updating figure: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_ERROR",
                messages=[MessageDto(
                    message=f"Error updating figure: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a table_figure",
    description="Performs a soft delete on a table_figure. Requires MANAGER role.",
)
def delete_table_figure(
    id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
    table_figure_service: ApplicationTableFigureServiceImpl = Depends(getTableFigureService),
):
    """Delete a table_figure by ID (soft delete).

    This is the standard REST DELETE operation that performs a soft delete
    (sets the deleted_at timestamp instead of removing the record).
    """
    # If user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        table_figure_service.delete_table_figure(id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error deleting figure: {str(e)}")
        # Handle error message based on content
        error_message = str(e).lower()

        if "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_404",
                    messages=[MessageDto(
                        message=f"TableFigure not found: {str(e)}"
                    )]
                ).dict(),
            )

        if "foreign key" in error_message or "constraint" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot delete figure: {str(e)}"
                    )]
                ).dict(),
            )

        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_ERROR",
                    messages=[MessageDto(
                        message=f"Error deleting figure: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting figure: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "/{id}/soft-delete",
    status_code=status.HTTP_200_OK,
    summary="Soft delete a table_figure",
    description="Soft deletes a table_figure by setting its deleted_at timestamp. Requires MANAGER role.",
)
def soft_delete_table_figure(
    id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
    table_figure_service: ApplicationTableFigureServiceImpl = Depends(getTableFigureService),
):
    """Soft delete a table_figure by setting deleted_at.

    This endpoint explicitly performs a soft delete operation
    (sets the deleted_at timestamp instead of removing the record).
    """
    # If user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        table_figure_service.soft_delete_table_figure(id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error soft deleting figure: {str(e)}")
        # Handle error message based on content
        error_message = str(e).lower()

        if "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_404",
                    messages=[MessageDto(
                        message=f"TableFigure not found: {str(e)}"
                    )]
                ).dict(),
            )

        if "foreign key" in error_message or "constraint" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot soft delete figure: {str(e)}"
                    )]
                ).dict(),
            )

        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="TABLE_FIGURE_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft deleting figure: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="TABLE_FIGURE_ERROR",
                messages=[MessageDto(
                    message=f"Error soft deleting figure: {str(e)}"
                )]
            ).dict(),
        )

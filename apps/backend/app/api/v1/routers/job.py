import io
import logging
import urllib.parse
from typing import List, Optional

import openpyxl
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse, StreamingResponse
from openpyxl.styles import Alignment, Border, Font, Side

from app.api.v1.middlewares.auth_middleware import (
    get_current_user,
    require_admin_or_manager,
    require_job_access,
    require_roles,
)
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.job_dtos import (
    AnalyzeJobRequestDto,
    AnalyzeJobResponseDto,
    ApplicationJobCreateRequestDto,
    ApplicationJobDetailedResponseDto,
    ApplicationJobGenerationStatusResponseDto,
    ApplicationJobPaginatedResponseDto,
    ApplicationJobResponseDto,
    ApplicationJobSetupRequestDto,
    ApplicationJobUpdateRequestDto,
)
from app.application.services.job_service_impl import ApplicationJobServiceImpl
from app.core.dependencies import (
    JobServiceProvider,
    getJobService,
    getJobServiceProvider,
)
from app.db.models.user import User
from app.shared.types.enums import JobUserType, UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Jobs"])


@router.get(
    "",
    response_model=ApplicationJobPaginatedResponseDto,
    summary="Get all jobs with pagination",
    description="Returns a paginated list of jobs. Requires MANAGER role.",
)
def get_jobs(
    page: int = Query(1, ge=1, description="Page number, starting from 1"),
    countPerPage: int = Query(1000, ge=1, le=5000, description="Number of items per page"),
    search: Optional[str] = Query(None, description="Search by job name or job code"),
    searchType: Optional[str] = Query("jobNumber", description="Search type: 'jobNumber' or 'name'"),
    sortBy: Optional[str] = Query(None, description="Sort by column. e.g. 'created_at:asc'"),
    expand: bool = Query(False, description="Include expanded data with related entities"),
    deleted: bool = Query(False, description="Include soft-deleted jobs"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
):
    """Get paginated jobs with optional filtering."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get paginated jobs with filtering
        jobs_data = application_job_service.get_jobs_paginated(
            page=page,
            countPerPage=countPerPage,
            search=search,
            searchType=searchType,
            sortBy=sortBy,
            expand=expand,
            deleted=deleted,
            userId=user.id,
            userRole=user.role
        )

        # Return data directly
        return jobs_data
    except Exception as e:
        logger.error(f"Error retrieving jobs: {str(e)}", exc_info=True)
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                       IndexError, NameError, UnboundLocalError, RuntimeError,
                       AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="JOB_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving jobs: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="JOB_ERROR",
                messages=[MessageDto(message=f"Error retrieving jobs: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{job_id}",
    response_model=ApplicationJobDetailedResponseDto,
    summary="Get job by ID with detailed information",
    description="Returns a job with detailed information including counts and lists. Requires MANAGER role.",
)
def get_job(
    job_id: str,
    user=Depends(require_job_access("job_id")),
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
):
    """Get a job by ID with detailed data."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get job with detailed information and user relation type
        job_data = application_job_service.get_job_detailed(job_id, user_id=user.id)

        # Handle not found case
        if not job_data:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="JOB_404",
                    messages=[MessageDto(
                        message=f"Job with ID {job_id} not found"
                    )]
                ).dict(),
            )

        # Return data directly
        return job_data
    except Exception as e:
        logger.error(f"Error retrieving job: {str(e)}", exc_info=True)
        # Handle different error types
        if isinstance(e, (TypeError, KeyError, AttributeError, IndexError,
                     NameError, UnboundLocalError, RuntimeError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="JOB_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving job: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="JOB_ERROR",
                messages=[MessageDto(message=f"Error retrieving job: {str(e)}")]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationJobResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new job",
    description="Creates a new job. Requires MANAGER role.",
)
def create_job(
    job: ApplicationJobCreateRequestDto,
    user=Depends(require_admin_or_manager()),
    service_provider: JobServiceProvider = Depends(getJobServiceProvider),
):
    """Create a new job."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get services
        application_job_service = service_provider.get_service()
        job_repository = service_provider.get_job_repository()

        # Create job
        job_data = application_job_service.create_job(job, user.id)

        # Add PJC user relation with role management
        if job.pjcUserId:
            logger.info(f"Assigning PJC user {job.pjcUserId} to job {job_data.id} with role updates")
            job_repository.assign_pjc_with_role_update(
                job_id=job_data.id,
                new_pjc_user_id=job.pjcUserId
            )

        # Return data directly
        return job_data
    except Exception as e:
        logger.error(f"Error creating job: {str(e)}", exc_info=True)
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, ImportError,
                        ModuleNotFoundError, RuntimeError, RecursionError,
                        ArithmeticError, ZeroDivisionError, OverflowError,
                        FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="CREATE_ERROR",
                    messages=[MessageDto(
                        message=f"Error creating job: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="JOB_ERROR",
                messages=[MessageDto(message=f"Error creating job: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{job_id}",
    response_model=ApplicationJobResponseDto,
    summary="Update a job",
    description="Updates an existing job. Requires MANAGER role.",
)
def update_job(
    job_id: str,
    job: ApplicationJobUpdateRequestDto,
    user=Depends(require_job_access("job_id", [JobUserType.JOB_PJC])),
    service_provider: JobServiceProvider = Depends(getJobServiceProvider),
):
    """Update an existing job."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get services
        application_job_service = service_provider.get_service()
        job_repository = service_provider.get_job_repository()

        # Update job
        job_data = application_job_service.update_job(
            job_id, job
        )

        # Handle not found case
        if not job_data:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="JOB_404",
                    messages=[MessageDto(
                        message=f"Job with ID {job_id} not found"
                    )]
                ).dict(),
            )

        # Update PJC user relation with role management
        if job.pjcUserId is not None:
            logger.info(f"Updating PJC user to {job.pjcUserId} for job {job_id} with role updates")
            job_repository.assign_pjc_with_role_update(
                job_id=job_id,
                new_pjc_user_id=job.pjcUserId
            )

        # Return data directly
        return job_data
    except Exception as e:
        logger.error(f"Error updating job: {str(e)}", exc_info=True)
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                       NameError, UnboundLocalError, RuntimeError, RecursionError,
                       ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="UPDATE_ERROR",
                    messages=[MessageDto(
                        message=f"Error updating job: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="JOB_ERROR",
                messages=[MessageDto(message=f"Error updating job: {str(e)}")]
            ).dict(),
        )


@router.post(
    "/{job_id}/soft-delete",
    status_code=status.HTTP_200_OK,
    summary="Soft delete a job",
    description="Soft deletes a job by setting its deleted_at timestamp. Requires MANAGER role.",
)
def soft_delete_job(
    job_id: str,
    user=Depends(require_admin_or_manager()),
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
):
    """Soft delete a job by setting deleted_at."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Soft delete job
        success = application_job_service.soft_delete_job(job_id)

        # Handle not found case
        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="JOB_404",
                    messages=[MessageDto(
                        message=f"Job with ID {job_id} not found"
                    )]
                ).dict(),
            )

        # Return success message
        return None
    except Exception as e:
        logger.error(f"Error soft deleting job: {str(e)}", exc_info=True)

        # Double-check for constraint-related errors in general exceptions
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, RecursionError,
                        ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="JOB_ERROR",
                    messages=[MessageDto(
                        message="Cannot soft delete job: It has associated records (equipments, drawings, etc.) that need to be deleted first"
                    )]
                ).dict(),
            )

        # Handle a wider range of errors
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="JOB_ERROR",
                messages=[MessageDto(
                    message=f"Error soft deleting job: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{job_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a job",
    description="Performs a hard delete on a job (completely removes from database). Requires MANAGER role.",
)
def delete_job(
    job_id: str,
    user=Depends(require_admin_or_manager()),
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
):
    """Delete a job by ID (hard delete).

    This is the standard REST DELETE operation that performs a hard delete
    (completely removes the record from the database).
    """
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Delete job (hard delete)
        success = application_job_service.delete_job(job_id)

        # Handle not found case
        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="JOB_404",
                    messages=[MessageDto(
                        message=f"Job with ID {job_id} not found"
                    )]
                ).dict(),
            )

        # Return success message
        return None

    except Exception as e:
        logger.error(f"Error deleting job: {str(e)}", exc_info=True)

        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, RecursionError,
                        ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="JOB_ERROR",
                    messages=[MessageDto(message=f"Error deleting job: {str(e)}")]
                ).dict(),
            )

        # Handle a wider range of errors
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DELETE_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting job: {str(e)}"
                )]
            ).dict(),
        )

@router.post(
    "/{job_id}/analyze",
    response_model=AnalyzeJobResponseDto,
    summary="Start analysis for a job",
    description="Launches analysis for a specific job by triggering Step Functions pipeline.",
)
async def analyze_job(
    job_id: str,
    request: AnalyzeJobRequestDto,
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
    user=Depends(require_job_access("job_id", [JobUserType.JOB_PJC])),
) -> AnalyzeJobResponseDto:
    if isinstance(user, JSONResponse):
        return user
    """
    Start analysis for a job by triggering Step Functions pipeline.
    This will process all drawings and extract structured data.
    """
    return await application_job_service.analyze_job(job_id, request)

@router.get(
    "/{job_id}/summary/excel",
    summary="Download job summary as Excel file",
    description="Downloads a job summary report as an Excel file with optional drawing type filtering. Requires EDITOR or MANAGER role.",
)
def download_job_summary_excel(
    job_id: str,
    drawing_types: List[str] = Query(default=None, description="List of drawing types to include in the export"),
    user=Depends(require_job_access("job_id")),
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
):
    """
    Download job summary as an Excel file.

    Args:
        job_id: Required - The ID of the job to download summary for
        drawing_types: Optional - List of drawing types to filter by. If not provided, all types included.

    Returns:
        StreamingResponse with Excel file content
    """
    if isinstance(user, JSONResponse):
        return user

    try:
        # Verify job exists
        job_data = application_job_service.get_job_detailed(job_id, user_id=user.id)
        if not job_data:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="JOB_404",
                    messages=[MessageDto(
                        message=f"Job with ID {job_id} not found"
                    )]
                ).dict(),
            )

        # Get summary data
        summary_data = application_job_service.get_job_summary(job_id)
        if not summary_data:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="SUMMARY_404",
                    messages=[MessageDto(
                        message=f"Summary data not found for job {job_id}"
                    )]
                ).dict(),
            )

        # Get entity data for the dump sheet
        entity_data = application_job_service.get_job_entities_for_excel(job_id, drawing_types)

        # Create Excel workbook with multiple sheets
        workbook = openpyxl.Workbook()

        # Remove default sheet
        workbook.remove(workbook.active)

        # Create Summary sheet
        summary_sheet = workbook.create_sheet("Summary")
        _create_summary_sheet(summary_sheet, summary_data, drawing_types)

        # Create separate sheets for each entity type
        entity_sheets = [
            ("Drawings", "drawings"),
            ("Tables", "table_figures"),
            ("Floors", "floors"),
            ("Rooms", "rooms"),
            ("Equipments", "equipments")
        ]

        for sheet_name, entity_key in entity_sheets:
            entity_sheet = workbook.create_sheet(sheet_name)
            entity_list = entity_data.get(entity_key, [])
            _create_entity_sheet(entity_sheet, entity_list, sheet_name)

        # Save to BytesIO
        excel_buffer = io.BytesIO()
        workbook.save(excel_buffer)
        excel_buffer.seek(0)

        # Generate filename with required format: analyze-{job_id}-{downloaded_date: YYYYmmdd-HHMMSS}.xlsx
        from datetime import datetime
        download_date = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"analyze-{job_id}-{download_date}.xlsx"

        # Log for debugging
        logger.info(f"Generated filename: {filename}")

        # Encode filename for HTTP Content-Disposition header
        encoded_filename = encode_filename_for_header(filename)

        # Log for debugging
        logger.info(f"Encoded Content-Disposition: {encoded_filename}")

        # Return as streaming response
        return StreamingResponse(
            io.BytesIO(excel_buffer.read()),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": encoded_filename,
                "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            }
        )

    except Exception as e:
        logger.error(f"Error generating Excel summary for job {job_id}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EXCEL_GENERATION_ERROR",
                messages=[MessageDto(message=f"Error generating Excel file: {str(e)}")]
            ).dict(),
        )


def _create_summary_sheet(worksheet, summary_data, drawing_types=None):
    """Create the Summary sheet with English labels matching the screenshot format."""

    # Define styles
    header_font = Font(bold=True, size=11)
    normal_font = Font(size=10)

    # Job information section
    worksheet["A1"] = "Extraction Summary"
    worksheet["A1"].font = header_font

    worksheet["A3"] = "Project Name:"
    worksheet["A3"].font = header_font
    worksheet["B3"] = summary_data.job_name
    worksheet["B3"].font = normal_font

    worksheet["A5"] = "Extraction Date"
    worksheet["A5"].font = header_font
    if summary_data.extraction_date:
        worksheet["B5"] = summary_data.extraction_date.strftime("%Y/%m/%d")
    else:
        worksheet["B5"] = "Not Executed"
    worksheet["B5"].font = normal_font

    worksheet["A7"] = "Source Files:"
    worksheet["A7"].font = header_font

    # Add source files
    current_row = 8
    for file_name in summary_data.source_files:
        worksheet[f"B{current_row}"] = f"• {file_name}"
        worksheet[f"B{current_row}"].font = normal_font
        current_row += 1

    # Building names section - ensure proper spacing
    current_row += 1  # Add space after source files
    worksheet[f"A{current_row}"] = "Building Names:"
    worksheet[f"A{current_row}"].font = header_font

    current_row += 1
    if summary_data.buildings and len(summary_data.buildings) > 0:
        for building in summary_data.buildings:
            worksheet[f"B{current_row}"] = building
            worksheet[f"B{current_row}"].font = normal_font
            current_row += 1
    else:
        worksheet[f"B{current_row}"] = "No building information"
        worksheet[f"B{current_row}"].font = normal_font
        current_row += 1

    # Entity count table
    table_start_row = current_row + 2
    worksheet[f"A{table_start_row}"] = "Extraction Count"
    worksheet[f"A{table_start_row}"].font = header_font

    # Table headers
    headers_row = table_start_row + 1
    headers = ["", "Design", "Structure", "Electrical Equipment", "Mechanical Equipment", "Other", "Total"]
    for col, header in enumerate(headers, 1):
        cell = worksheet.cell(row=headers_row, column=col)
        cell.value = header
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        # Add border
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    # Table data
    entity_labels = ["Drawings", "Tables", "Floors", "Rooms", "Equipments"]
    entity_keys = ["drawings", "table_figures", "floors", "rooms", "equipments"]

    for row_idx, (label, key) in enumerate(zip(entity_labels, entity_keys), 1):
        current_row = headers_row + row_idx
        entity_summary = getattr(summary_data, key)

        worksheet.cell(row=current_row, column=1, value=label).font = normal_font
        worksheet.cell(row=current_row, column=2, value=entity_summary.design).font = normal_font
        worksheet.cell(row=current_row, column=3, value=entity_summary.structure).font = normal_font
        worksheet.cell(row=current_row, column=4, value=entity_summary.electrical).font = normal_font
        worksheet.cell(row=current_row, column=5, value=entity_summary.mechanical).font = normal_font
        worksheet.cell(row=current_row, column=6, value=entity_summary.other).font = normal_font
        worksheet.cell(row=current_row, column=7, value=entity_summary.total).font = normal_font

        # Add borders to all cells in the row
        for col in range(1, 8):
            worksheet.cell(row=current_row, column=col).border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

    # Set column widths
    worksheet.column_dimensions['A'].width = 15
    worksheet.column_dimensions['B'].width = 15
    worksheet.column_dimensions['C'].width = 15
    worksheet.column_dimensions['D'].width = 15
    worksheet.column_dimensions['E'].width = 15
    worksheet.column_dimensions['F'].width = 15
    worksheet.column_dimensions['G'].width = 15


def _create_entity_sheet(worksheet, entity_list, sheet_name):
    """Create a sheet for a specific entity type with English headers and UI-visible fields only."""

    # Debug logging
    logger.info(f"Creating {sheet_name} sheet with {len(entity_list)} entities")
    if entity_list:
        logger.info(f"Sample entity data: {entity_list[0]}")

    # Define styles
    header_font = Font(bold=True, size=10)
    normal_font = Font(size=10)

    # Define columns based on entity type (matching UI fields exactly) with updated headers
    if sheet_name == "Drawings":
        headers = ["ID", "Drawing Name", "Source File Name", "Page", "Extracted Drawing Type", "Drawing Type"]
        field_keys = ["id", "name", "file", "page", "extracted_type", "uploaded_drawing_type"]
    elif sheet_name == "Tables":
        headers = ["ID", "Table Name", "Extracted Table Type", "Drawing Type"]
        field_keys = ["id", "name", "extracted_type", "uploaded_drawing_type"]
    elif sheet_name == "Floors":
        headers = ["ID", "Floor Name", "Drawing Type"]
        field_keys = ["id", "name", "uploaded_drawing_type"]
    elif sheet_name == "Rooms":
        headers = ["ID", "Room Name", "Drawing Type"]
        field_keys = ["id", "name", "uploaded_drawing_type"]
    elif sheet_name == "Equipments":
        headers = ["ID", "Equipment Name", "Equipment Code", "Extracted Table Type", "Drawing Type"]
        field_keys = ["id", "name", "code", "extracted_type", "uploaded_drawing_type"]
    else:
        # Fallback for unknown sheet types
        headers = ["ID", "Name"]
        field_keys = ["id", "name"]

    # Sort entity_list for drawings: first by file name (ascending), then by page (ascending)
    if sheet_name == "Drawings":
        def sort_key(entity):
            # Get file name and page for sorting
            file_name = entity.get('file', '') or ''
            page = entity.get('page', '')
            # Convert page to integer for proper numeric sorting, use 0 if empty/invalid
            try:
                page_num = int(page) if page and str(page).strip() else 0
            except (ValueError, TypeError):
                page_num = 0
            return (file_name, page_num)

        entity_list = sorted(entity_list, key=sort_key)
        logger.info(f"Sorted {len(entity_list)} drawings by file name and page")

    # Headers in row 1
    for col, header in enumerate(headers, 1):
        cell = worksheet.cell(row=1, column=col)
        cell.value = header
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        # Add border
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    # Data rows starting from row 2
    current_row = 2

    for entity in entity_list:
        for col, field_key in enumerate(field_keys, 1):
            # Get field value with appropriate processing
            if field_key == "uploaded_drawing_type":
                # Convert uploaded_drawing_type to English display format
                drawing_type = entity.get('uploaded_drawing_type', '')
                if drawing_type == 'design':
                    value = 'Design'
                elif drawing_type == 'structure':
                    value = 'Structure'
                elif drawing_type == 'electrical':
                    value = 'Electrical Equipment'
                elif drawing_type == 'mechanical':
                    value = 'Mechanical Equipment'
                elif drawing_type == 'other':
                    value = 'Other'
                else:
                    value = drawing_type or '—'
            elif field_key == "file":
                # For drawings, show source file name
                value = entity.get('file', '') or '—'
            elif field_key == "page":
                # For drawings, show page number
                page_val = entity.get('page', '')
                value = str(page_val) if page_val else '—'
            elif field_key == "extracted_type":
                # Show extracted type
                value = entity.get('extracted_type', '') or '—'
            elif field_key == "code":
                # For equipments, show code
                value = entity.get('code', '') or '—'
            else:
                # Default field processing (id, name)
                value = entity.get(field_key, '') or '—'

            worksheet.cell(row=current_row, column=col, value=value).font = normal_font

            # Add borders
            worksheet.cell(row=current_row, column=col).border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

        current_row += 1

    # Debug logging for final result
    logger.info(f"Created {sheet_name} sheet with {current_row - 2} data rows")

    # Set column widths based on content (UI-visible fields only) with updated headers
    column_widths = {
        # ID, Drawing Name, Source File Name, Page, Extracted Drawing Type, Drawing Type
        "Drawings": [40, 25, 25, 10, 20, 15],
        # ID, Table Name, Extracted Table Type, Drawing Type
        "Tables": [40, 30, 20, 15],
        # ID, Floor Name, Drawing Type
        "Floors": [40, 30, 15],
        # ID, Room Name, Drawing Type
        "Rooms": [40, 30, 15],
        # ID, Equipment Name, Equipment Code, Extracted Table Type, Drawing Type
        "Equipments": [40, 25, 20, 20, 15]
    }

    widths = column_widths.get(sheet_name, [40, 30])
    for i, width in enumerate(widths, 1):
        worksheet.column_dimensions[chr(64 + i)].width = width

def encode_filename_for_header(filename: str) -> str:
    """
    Encode filename for HTTP Content-Disposition header.
    Handles Unicode characters using RFC 5987 encoding.

    Args:
        filename: The filename to encode

    Returns:
        str: Properly encoded Content-Disposition header value
    """
    # Handle edge cases
    if not filename:
        filename = "download.xlsx"

    # Remove any potentially problematic characters for headers
    # Keep only safe characters and Unicode
    safe_filename = "".join(c for c in filename if c.isprintable() or ord(c) > 127)
    if not safe_filename:
        safe_filename = "download.xlsx"

    try:
        # First try ASCII encoding (fastest for ASCII-only filenames)
        safe_filename.encode('ascii')
        # Escape quotes in ASCII filenames and ensure proper formatting
        escaped_filename = safe_filename.replace('"', '\\"')
        return f'attachment; filename="{escaped_filename}"'
    except UnicodeEncodeError:
        # If filename contains non-ASCII characters, use RFC 5987 encoding
        encoded_filename = urllib.parse.quote(safe_filename, safe='')
        return f"attachment; filename*=UTF-8''{encoded_filename}"


@router.get(
    "/{job_id}/generation_status",
    response_model=ApplicationJobGenerationStatusResponseDto,
    summary="Get generation status for a job",
    description="Returns the latest generation status for a given job_id. Requires EDITOR or MANAGER role.",
)
def get_job_generation_status(
    job_id: str,
    user=Depends(require_job_access("job_id")),
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
):
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get job generation status
        generation_status = application_job_service.get_job_generation_status(job_id)

        # Return data directly
        return generation_status
    except Exception as e:
        logger.error(f"Error retrieving job generation status: {str(e)}", exc_info=True)
        # Handle different error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                       NameError, UnboundLocalError, RuntimeError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="JOB_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving job generation status: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="JOB_ERROR",
                messages=[MessageDto(message=f"Error retrieving job generation status: {str(e)}")]
            ).dict(),
        )

@router.get(
    "/{job_id}/file/{type}/{file_id}",
    summary="Download job thumbnail image",
    description="Download thumbnail image for a specific file in a job. Requires authentication.",
    responses={
        200: {"description": "Image downloaded successfully"},
        401: {"description": "Authentication required"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "Image not found"}
    }
)
async def download_job_thumbnail(
    job_id: str,
    type: str,
    file_id: str,
    user=Depends(require_job_access("job_id")),
):
    """
    Download thumbnail image for a specific file in a job.

    Args:
        job_id: Job ID
        type: Type of file (drawings, rooms, table_figures, equipments)
        file_id: File ID without extension

    Returns:
        StreamingResponse with image content

    The image path will be constructed as: {job_id}/extracted/{type}/thumbnails/{file_id}.png
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    # Validate type parameter
    valid_types = ["diagrams", "drawings", "rooms", "figures", "table_figures", "equipments"]
    if type not in valid_types:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="INVALID_TYPE",
                messages=[MessageDto(message=f"Invalid type '{type}'. Must be one of: {', '.join(valid_types)}")]
            ).dict(),
        )

    try:
        if type == "drawings":
            type = "diagrams"
        if type == "table_figures":
            type = "figures"

        # Construct the file path
        file_path = f"{job_id}/extracted/{type}/thumbnails/{file_id}.png"

        # Import here to avoid circular imports
        from app.infrastructure.storage.aws_s3_storage_impl import AWSS3StorageImpl

        aws_s3_storage_impl = AWSS3StorageImpl()
        file_stream = await aws_s3_storage_impl.download_image(file_path)

        # Ensure we're at the beginning of the stream
        file_stream.seek(0)

        # Get the file size for Content-Length header
        file_stream.seek(0, 2)  # Seek to end
        file_size = file_stream.tell()
        file_stream.seek(0)  # Seek back to beginning

        # Extract filename from path for Content-Disposition header
        filename = f"{file_id}.png"
        content_disposition = encode_filename_for_header(filename)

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
            media_type="image/png",
            headers=headers,
        )

    except Exception as e:
        logger.error(f"Error in download_job_thumbnail: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="FILE_NOT_FOUND",
                messages=[MessageDto(message=f"Failed to download thumbnail: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{job_id}/summary",
    summary="Get job summary data",
    description="Get job summary data including entity counts by drawing type. Requires authentication.",
    responses={
        200: {"description": "Job summary data retrieved successfully"},
        401: {"description": "Authentication required"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "Job not found"}
    }
)
async def get_job_summary(
    job_id: str,
    user=Depends(require_job_access("job_id")),
    application_job_service: ApplicationJobServiceImpl = Depends(getJobService),
):
    """
    Get job summary data including entity counts by drawing type.

    Args:
        job_id: Job ID
        user: Authenticated user with appropriate role
        application_job_service: Job service instance

    Returns:
        ApplicationJobSummaryResponseDto with job summary data
    """
    # If user is a JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get summary data
        summary_data = application_job_service.get_job_summary(job_id)

        if not summary_data:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="JOB_NOT_FOUND",
                    messages=[MessageDto(message=f"Job with ID {job_id} not found")]
                ).dict(),
            )

        return summary_data

    except Exception as e:
        logger.error(f"Error getting job summary for {job_id}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="SUMMARY_ERROR",
                messages=[MessageDto(message=f"Error retrieving job summary: {str(e)}")]
            ).dict(),
        )


@router.post(
    "/{job_id}/setup",
    response_model=None,
    status_code=status.HTTP_200_OK,
)
def setup_job(
    job_id: str,
    payload: ApplicationJobSetupRequestDto,
    user: User = Depends(get_current_user),
    provider: JobServiceProvider = Depends(getJobServiceProvider),
) -> JSONResponse:
    """
    Setup job with buildings, job-specific PJC, and staff.

    - **MANAGER**: Can setup buildings, job-pjc users, and staff for their jobs
    - **JOB_PJC (EDITOR)**: Can setup buildings and staff for jobs they coordinate
    - Buildings: Associate buildings with the job
    - Job PJC: Associate users with the job (type=JOB_PJC)
    - Staff: Associate users with the job (type=STAFF)
    """
    # Permission check: MANAGER or EDITOR with JOB_PJC relation
    is_manager = user.role == UserRole.MANAGER
    is_job_pjc = False

    if user.role == UserRole.EDITOR:
        # Check if EDITOR has JOB_PJC relation to this job
        job_repository = provider.get_job_repository()
        relation_type = job_repository.get_user_job_relation_type(job_id, user.id)
        is_job_pjc = (relation_type == JobUserType.JOB_PJC)

    if not (is_manager or is_job_pjc):
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content=ErrorResponseDto(
                code="FORBIDDEN",
                messages=[MessageDto(
                    message="Only managers or job coordinators can setup jobs"
                )]
            ).dict(),
        )

    # Verify job exists and user has access
    job_service = provider.get_service()
    job = job_service.get_job(job_id)
    if not job:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="NOT_FOUND",
                messages=[MessageDto(message="Job not found")]
            ).dict(),
        )

    try:
        job_repository = provider.get_job_repository()

        # Get current relations
        current_buildings = set(job_repository.get_job_buildings(job_id))

        # Get current users by type
        all_job_users = job_repository.get_job_users(job_id)
        current_job_pjc_users = set(u.user_id for u in all_job_users if u.type == JobUserType.JOB_PJC)
        current_staff_users = set(u.user_id for u in all_job_users if u.type == JobUserType.STAFF)

        # For JOB_PJC users, restrict to buildings and staff modifications only
        if is_job_pjc and not is_manager:
            # JOB_PJC users can modify buildings and staff, but not job-pjc users
            target_buildings = set(payload.buildingIds)  # Allow building modifications
            target_job_pjc_users = current_job_pjc_users  # Keep existing job-pjc users unchanged
            target_staff_users = set(payload.userIds)  # Allow staff modifications
        else:
            # MANAGER users can modify all fields
            target_buildings = set(payload.buildingIds)
            target_job_pjc_users = set(payload.jobPjcUserIds)
            target_staff_users = set(payload.userIds)

        # Update building relations (MANAGER and JOB_PJC can do this)
        if is_manager or is_job_pjc:
            buildings_to_add = target_buildings - current_buildings
            buildings_to_remove = current_buildings - target_buildings

            for building_id in buildings_to_add:
                job_repository.add_building_to_job(job_id, building_id)

            for building_id in buildings_to_remove:
                job_repository.remove_building_from_job(job_id, building_id)

        # Update JOB_PJC user relations (only for MANAGER)
        if is_manager:
            job_pjc_users_to_add = target_job_pjc_users - current_job_pjc_users
            job_pjc_users_to_remove = current_job_pjc_users - target_job_pjc_users

            for user_id in job_pjc_users_to_add:
                job_repository.add_user_to_job(job_id, user_id, JobUserType.JOB_PJC)

            for user_id in job_pjc_users_to_remove:
                job_repository.remove_user_from_job(job_id, user_id)

        # Update STAFF user relations (both MANAGER and JOB_PJC can do this)
        staff_users_to_add = target_staff_users - current_staff_users
        staff_users_to_remove = current_staff_users - target_staff_users

        for user_id in staff_users_to_add:
            job_repository.add_user_to_job(job_id, user_id, JobUserType.STAFF)

        for user_id in staff_users_to_remove:
            job_repository.remove_user_from_job(job_id, user_id)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Setup completed successfully"},
        )

    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="INVALID_REQUEST",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error in setup_job for {job_id}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="INTERNAL_ERROR",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )

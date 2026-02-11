from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DomainTableFigureBase(BaseModel):
    """Base model for TableFigure domain models"""
    name: str
    extracted_type: Optional[str] = None
    uploaded_drawing_type: Optional[str] = None
    columns: Optional[list] = None
    column_with_code: Optional[str] = None  # Column containing codes (can be null)
    records: Optional[list] = None  # Table records with cells (can be empty array)
    job_id: Optional[str] = None  # Job foreign key
    generation_id: Optional[str] = None  # Generation foreign key


class DomainTableFigureCreateModel(DomainTableFigureBase):
    """Model for creating a new table_figure"""
    pass


class DomainTableFigureUpdateModel(BaseModel):
    """Model for updating an existing table_figure"""
    id: str
    name: Optional[str] = None
    extracted_type: Optional[str] = None
    uploaded_drawing_type: Optional[str] = None
    columns: Optional[list] = None
    column_with_code: Optional[str] = None
    records: Optional[list] = None
    job_id: Optional[str] = None  # Job foreign key
    generation_id: Optional[str] = None  # Generation foreign key


class DomainTableFigureResponseModel(DomainTableFigureBase):
    """Model for table_figure response"""
    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


# Removed DomainTableFigureExpandedModel as it's no longer needed
# Use DomainTableFigureResponseModel directly


class DomainTableFigureFilterModel(BaseModel):
    """Model for filtering table_figures in queries"""
    search: Optional[str] = None
    job_id: Optional[str] = None  # Filter by job
    deleted: Optional[bool] = False
    # Removed expand parameter as it's no longer used

#!/usr/bin/env python3
"""
Script to get figure.json files from S3 and migrate them to the database.
"""

import json
import logging
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import boto3

# Import our batch config
from batch_config import config
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker
from utils import generate_deterministic_uuid

from app.db.models.job import Job
from app.shared.constants import FIGURE_TYPE_JA_TO_EN, FigureTypeEn

subprocess.check_call([sys.executable, "-m", "pip", "install", "pymysql"])
sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).parent.parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create database engine and session factory
engine = create_engine(config.db_url)
DBSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def map_japanese_figure_type_to_english(japanese_type: str) -> str:
    """
    Convert Japanese figure type to English database value

    Args:
        japanese_type: Type from JSON (e.g., '凡例')

    Returns:
        English database value (e.g., 'legend')
    """
    if not japanese_type:
        return FigureTypeEn.OTHER

    # Strip whitespace and get mapping
    normalized_type = japanese_type.strip()

    # Use the mapping from constants, default to 'other' if not found
    english_type = FIGURE_TYPE_JA_TO_EN.get(normalized_type, FigureTypeEn.OTHER)

    logger.info(f"Mapped figure type: '{japanese_type}' -> '{english_type}'")
    return english_type

def get_projects_from_db() -> List[Dict[str, Any]]:
    """Get all active projects from the database."""
    db = DBSession()
    try:
        projects = db.execute(
            select(Job)
            .where(Job.deleted_at.is_(None))
        ).scalars().all()

        return [{"id": p.id, "name": p.name} for p in projects]
    finally:
        db.close()

def get_figures_from_s3(project_id: str) -> List[Dict[str, Any]]:
    """Get all figure JSON files for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Use the new S3 structure directly: {project_id}/extracted/figures/
        figure_prefix = f"{project_id}/extracted/figures/"

        logger.info(f"Looking for figure files in s3://{config.aws_s3_bucket_structured_data}/{figure_prefix}")

        response = s3_client.list_objects_v2(
            Bucket=config.aws_s3_bucket_structured_data,
            Prefix=figure_prefix
        )

        figure_files = []
        for obj in response.get('Contents', []):
            if obj['Key'].endswith('.json'):
                logger.info(f"Found figure file: {obj['Key']}")
                # Get the figure JSON file
                try:
                    file_obj = s3_client.get_object(
                        Bucket=config.aws_s3_bucket_structured_data,
                        Key=obj['Key']
                    )
                    figure_data = json.loads(file_obj['Body'].read().decode('utf-8'))
                    figure_files.append(figure_data)
                except Exception as e:
                    logger.error(f"Error reading figure file {obj['Key']}: {e}")

        return figure_files

    except Exception as e:
        logger.error(f"Error getting figures from S3 for project {project_id}: {e}")
        return []

def migrate_figures_to_db(project_id: str, figures: List[Dict[str, Any]]) -> None:
    """Migrate figure data to the database using direct SQL to bypass foreign key validation."""
    db = DBSession()
    try:
        for figure_data in figures:
            try:
                # Convert S3 figure ID to UUID for database
                # Handle string IDs like "FIG001", "00000001"
                original_id = figure_data['id']
                try:
                    uuid.UUID(original_id)  # Check if it's already a valid UUID
                    figure_id = original_id
                except ValueError:
                    # Generate a deterministic UUID using the shared utility function
                    figure_id = generate_deterministic_uuid(project_id, original_id)
                    logger.info(f"Generated UUID {figure_id} for figure {original_id}")

                name = figure_data['name']

                # Convert Japanese type to English
                # japanese_type = figure_data.get('type', '')
                # english_type = map_japanese_figure_type_to_english(japanese_type)
                extracted_type = figure_data.get('extracted_type', '')
                uploaded_drawing_type = figure_data.get('uploaded_diagram_type', '')

                # Handle new figure data fields from JSON
                columns = figure_data.get('columns')  # Array of column names
                column_with_code = figure_data.get('column_with_code')  # String field (can be null)
                records = figure_data.get('records')  # Array of records (can be empty)

                # Check if table_figure already exists
                exists_sql = text("SELECT 1 FROM table_figures WHERE id = :id LIMIT 1")
                result = db.execute(exists_sql, {"id": figure_id}).first()

                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                if result:
                    # Update existing table_figure using direct SQL (new fields only)
                    update_sql = text("""
                        UPDATE table_figures
                        SET name = :name,
                            extracted_type = :extracted_type,
                            uploaded_drawing_type = :uploaded_drawing_type,
                            columns = :columns,
                            column_with_code = :column_with_code,
                            records = :records,
                            job_id = :project_id,
                            updated_at = :updated_at
                        WHERE id = :id
                    """)

                    db.execute(
                        update_sql,
                        {
                            "id": figure_id,
                            "name": name,
                            "extracted_type": extracted_type,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "columns": json.dumps(columns) if columns else None,
                            "column_with_code": column_with_code,
                            "records": json.dumps(records) if records else None,
                            "project_id": project_id,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Updated table_figure {figure_id} ({original_id}) in database")
                else:
                    # Insert new table_figure using direct SQL (new fields only)
                    insert_sql = text("""
                        INSERT INTO table_figures
                        (id, name, extracted_type, uploaded_drawing_type, columns, column_with_code, records, job_id, created_at, updated_at)
                        VALUES
                        (:id, :name, :extracted_type, :uploaded_drawing_type, :columns, :column_with_code, :records, :project_id, :created_at, :updated_at)
                    """)

                    db.execute(
                        insert_sql,
                        {
                            "id": figure_id,
                            "name": name,
                            "extracted_type": extracted_type,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "columns": json.dumps(columns) if columns else None,
                            "column_with_code": column_with_code,
                            "records": json.dumps(records) if records else None,
                            "project_id": project_id,
                            "created_at": now,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Added new table_figure {figure_id} ({original_id}) to database: {name} (ExtractedType: {extracted_type}, UploadedDrawingType: {uploaded_drawing_type}, Columns: {len(columns) if columns else 0}, Records: {len(records) if records else 0})")

                db.commit()

            except Exception as e:
                db.rollback()
                logger.error(f"Error migrating table_figure {figure_data.get('id', 'unknown')} to database: {e}")
    finally:
        db.close()

def is_valid_uuid(val):
    """Check if a string is a valid UUID."""
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, AttributeError):
        return False

def main():
    """Main function to get table_figures from S3 and migrate them to the database."""
    logger.info("Starting table_figure migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get table_figures from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get table_figures from S3
        figures = get_figures_from_s3(project['id'])

        if not figures:
            logger.warning(f"No table_figures found for project {project['id']}")
            continue

        logger.info(f"Found {len(figures)} table_figures for project {project['id']}")

        # Migrate table_figures to database
        migrate_figures_to_db(project['id'], figures)

    logger.info("TableFigure migration complete")

if __name__ == "__main__":
    main()

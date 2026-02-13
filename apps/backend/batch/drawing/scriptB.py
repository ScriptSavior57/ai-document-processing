#!/usr/bin/env python3
"""
Script to get drawing.json files from S3 and migrate them to the database.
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
from batch_config import config
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker
from utils import generate_deterministic_uuid

from app.db.models.folder import (
    Folder,  # noqa: F401 # Needed for SQLAlchemy relationships
)
from app.db.models.job import Job
from app.db.models.user import User  # noqa: F401 # Needed for SQLAlchemy relationships
from app.shared.constants import DRAWING_TYPE_JA_TO_EN, DrawingTypeEn

# Set up Python path first
sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).parent.parent.parent))

# Try to install pymysql if it's missing
subprocess.check_call([sys.executable, "-m", "pip", "install", "pymysql"])

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create database engine and session factory
engine = create_engine(config.db_url)
DBSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def map_japanese_drawing_type_to_english(japanese_type: str) -> str:
    """
    Convert drawing type to English database value

    Args:
        japanese_type: Type from JSON (e.g., 'Architecture')

    Returns:
        English database value (e.g., 'architecture')
    """
    if not japanese_type:
        return DrawingTypeEn.OTHER

    # Strip whitespace and get mapping
    normalized_type = japanese_type.strip()

    # Use the mapping from constants, default to 'other' if not found
    english_type = DRAWING_TYPE_JA_TO_EN.get(normalized_type, DrawingTypeEn.OTHER)

    logger.info(f"Mapped drawing type: '{japanese_type}' -> '{english_type}'")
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

def get_drawings_from_s3(project_id: str) -> List[Dict[str, Any]]:
    """Get all drawing JSON files for a project from S3."""
    # Initialize S3 client with robust connection logic
    endpoint_url = config.aws_endpoint_url.strip()
    logger.info(f"Original endpoint URL: {endpoint_url}")

    # Try different endpoint URLs
    endpoint_urls = [
        endpoint_url,
        endpoint_url.replace('localstack', 'host.docker.internal') if endpoint_url else 'http://host.docker.internal:4566',
        'http://host.docker.internal:4566',
        'http://localhost:4566'
    ]

    s3_client = None
    connected = False

    for url in endpoint_urls:
        try:
            url = url.strip()
            logger.info(f"Trying to connect to S3 endpoint: {url}")
            s3_client = boto3.client(
                's3',
                endpoint_url=url,
                aws_access_key_id=config.aws_access_key_id.strip(),
                aws_secret_access_key=config.aws_secret_access_key.strip(),
                region_name=config.aws_region.strip()
            )
            # Test connection
            s3_client.list_buckets()
            logger.info(f"Successfully connected to S3 endpoint: {url}")
            connected = True
            break
        except Exception as e:
            logger.warning(f"Failed to connect to {url}: {e}")

    if not connected or s3_client is None:
        logger.error("Could not connect to any S3 endpoint. Returning empty list.")
        return []

    try:
        # List all drawing JSON files in the project's extracted/drawings directory
        # Using the new S3 structure: {project_id}/extracted/drawings/
        drawing_prefix = f"{project_id}/extracted/diagrams/"

        logger.info(f"Looking for drawing files in s3://{config.aws_s3_bucket_structured_data}/{drawing_prefix}")

        response = s3_client.list_objects_v2(
            Bucket=config.aws_s3_bucket_structured_data,
            Prefix=drawing_prefix
        )

        drawing_files = []
        for obj in response.get('Contents', []):
            if obj['Key'].endswith('.json'):
                logger.info(f"Found drawing file: {obj['Key']}")
                # Get the drawing JSON file
                try:
                    file_obj = s3_client.get_object(
                        Bucket=config.aws_s3_bucket_structured_data,
                        Key=obj['Key']
                    )
                    drawing_data = json.loads(file_obj['Body'].read().decode('utf-8'))
                    drawing_files.append(drawing_data)
                except Exception as e:
                    logger.error(f"Error reading drawing file {obj['Key']}: {e}")

        return drawing_files

    except Exception as e:
        logger.error(f"Error getting drawings from S3 for project {project_id}: {e}")
        return []

def migrate_drawings_to_db(project_id: str, drawings: List[Dict[str, Any]]) -> None:
    """Migrate drawing data to the database using direct SQL to bypass foreign key validation."""
    db = DBSession()
    try:
        for drawing_data in drawings:
            try:
                # Convert S3 drawing ID to UUID for database
                # Handle old string IDs like "00000001"
                original_id = drawing_data['id']
                try:
                    uuid.UUID(original_id)  # Check if it's already a valid UUID
                    drawing_id = original_id
                except ValueError:
                    # Generate a deterministic UUID using the shared utility function
                    drawing_id = generate_deterministic_uuid(project_id, original_id)
                    logger.info(f"Generated UUID {drawing_id} for drawing {original_id}")

                name = drawing_data['name']

                # Handle new fields from updated JSON structure
                file_name = drawing_data.get('file')  # e.g., "F002.pdf"
                uploaded_file_id = drawing_data.get('uploaded_file_id')  # UUID of uploaded file
                page_number = drawing_data.get('page')  # e.g., 1
                extracted_type = drawing_data.get('extracted_type')  # e.g., "Architecture"

                # Handle uploaded_drawing_type - if present use it, otherwise convert from extracted_type
                uploaded_drawing_type = drawing_data.get('uploaded_diagram_type')
                if not uploaded_drawing_type and extracted_type:
                    # Convert Japanese extracted type to English for uploaded_drawing_type
                    uploaded_drawing_type = map_japanese_drawing_type_to_english(extracted_type)
                elif not uploaded_drawing_type:
                    # Fallback to mapping legacy 'type' field
                    legacy_type = drawing_data.get('type', '')
                    uploaded_drawing_type = map_japanese_drawing_type_to_english(legacy_type)

                # Check if drawing already exists
                exists_sql = text("SELECT 1 FROM drawings WHERE id = :id LIMIT 1")
                result = db.execute(exists_sql, {"id": drawing_id}).first()

                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                if result:
                    # Update existing drawing using new schema fields
                    update_sql = text("""
                        UPDATE drawings
                        SET name = :name,
                            file = :file,
                            uploaded_file_id = :uploaded_file_id,
                            page = :page,
                            extracted_type = :extracted_type,
                            uploaded_drawing_type = :uploaded_drawing_type,
                            job_id = :project_id,
                            updated_at = :updated_at
                        WHERE id = :id
                    """)

                    db.execute(
                        update_sql,
                        {
                            "id": drawing_id,
                            "name": name,
                            "file": file_name,
                            "uploaded_file_id": uploaded_file_id,
                            "page": page_number,
                            "extracted_type": extracted_type,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "project_id": project_id,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Updated drawing {drawing_id} ({original_id}) in database")
                else:
                    # Insert new drawing using new schema fields
                    insert_sql = text("""
                        INSERT INTO drawings
                        (id, name, file, uploaded_file_id, page, extracted_type, uploaded_drawing_type, job_id, created_at, updated_at)
                        VALUES
                        (:id, :name, :file, :uploaded_file_id, :page, :extracted_type, :uploaded_drawing_type, :project_id, :created_at, :updated_at)
                    """)

                    db.execute(
                        insert_sql,
                        {
                            "id": drawing_id,
                            "name": name,
                            "file": file_name,
                            "uploaded_file_id": uploaded_file_id,
                            "page": page_number,
                            "extracted_type": extracted_type,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "project_id": project_id,
                            "created_at": now,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Added new drawing {drawing_id} ({original_id}) to database: {name} (ExtractedType: {extracted_type}, UploadedType: {uploaded_drawing_type}, File: {file_name}, Page: {page_number})")

                db.commit()

            except Exception as e:
                db.rollback()
                logger.error(f"Error migrating drawing {drawing_data.get('id', 'unknown')} to database: {e}")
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
    """Main function to get drawings from S3 and migrate them to the database."""
    logger.info("Starting drawing migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get drawings from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get drawings from S3
        drawings = get_drawings_from_s3(project['id'])

        if not drawings:
            logger.warning(f"No drawings found for project {project['id']}")
            continue

        logger.info(f"Found {len(drawings)} drawings for project {project['id']}")

        # Migrate drawings to database
        migrate_drawings_to_db(project['id'], drawings)

    logger.info("Drawing migration complete")

if __name__ == "__main__":
    main()

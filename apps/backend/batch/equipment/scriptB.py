#!/usr/bin/env python3
"""
Script to get Equipment.json files from S3 and migrate them to the database.
"""

# Try to install pymysql if it's missing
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

from app.db.models.job import Job

subprocess.check_call([sys.executable, "-m", "pip", "install", "pymysql"])
sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).parent.parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create database engine and session factory
engine = create_engine(config.db_url)
DBSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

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

def get_elements_from_s3(project_id: str) -> List[Dict[str, Any]]:
    """Get all element JSON files for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Use the new S3 structure directly: {project_id}/extracted/elements/
        element_prefix = f"{project_id}/extracted/elements/"

        logger.info(f"Looking for element files in s3://{config.aws_s3_bucket_structured_data}/{element_prefix}")

        response = s3_client.list_objects_v2(
            Bucket=config.aws_s3_bucket_structured_data,
            Prefix=element_prefix
        )

        element_files = []
        for obj in response.get('Contents', []):
            if obj['Key'].endswith('.json'):
                logger.info(f"Found element file: {obj['Key']}")
                # Get the element JSON file
                file_obj = s3_client.get_object(
                    Bucket=config.aws_s3_bucket_structured_data,
                    Key=obj['Key']
                )
                element_data = json.loads(file_obj['Body'].read().decode('utf-8'))
                element_files.append(element_data)

        return element_files

    except Exception as e:
        logger.error(f"Error getting elements from S3 for project {project_id}: {e}")
        return []

def migrate_elements_to_db(project_id: str, elements: List[Dict[str, Any]]) -> None:
    """Migrate element data to the database using direct SQL to bypass foreign key validation."""
    db = DBSession()
    try:
        for element_data in elements:
            try:
                # Convert S3 element ID to UUID for database
                # If the ID is already a UUID, use it as is
                original_id = element_data['id']
                try:
                    uuid.UUID(original_id)  # Check if it's already a valid UUID
                    equipment_id = original_id
                except ValueError:
                    # Generate a deterministic UUID using the shared utility function
                    equipment_id = generate_deterministic_uuid(project_id, original_id)
                    logger.info(f"Generated UUID {equipment_id} for element {original_id}")

                name = element_data['name']
                code = element_data.get('code')
                extracted_type = element_data.get('extracted_type')
                uploaded_drawing_type = element_data.get('uploaded_diagram_type')
                status = element_data.get('status', 'Available')

                # Process foreign keys if they exist
                generation_id = element_data.get('generation_id')
                file_id = element_data.get('file_id')
                table_figure_id = element_data.get('figure_id')
                room_id = element_data.get('room_id')

                # Convert non-UUID IDs to UUIDs if needed using the utility function
                if generation_id and not is_valid_uuid(generation_id):
                    generation_id = generate_deterministic_uuid(project_id, generation_id)

                if file_id and not is_valid_uuid(file_id):
                    file_id = generate_deterministic_uuid(project_id, file_id)

                if table_figure_id and not is_valid_uuid(table_figure_id):
                    table_figure_id = generate_deterministic_uuid(project_id, table_figure_id)

                if room_id and not is_valid_uuid(room_id):
                    room_id = generate_deterministic_uuid(project_id, room_id)

                # Check if element already exists
                exists_sql = text("SELECT 1 FROM equipments WHERE id = :id LIMIT 1")
                result = db.execute(exists_sql, {"id": equipment_id}).first()

                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                if result:
                    # Update existing element using direct SQL
                    update_sql = text("""
                        UPDATE equipments
                        SET name = :name,
                            status = :status,
                            code = :code,
                            extracted_type = :extracted_type,
                            uploaded_drawing_type = :uploaded_drawing_type,
                            job_id = :project_id,
                            generation_id = :generation_id,
                            file_id = :file_id,
                            table_figure_id = :table_figure_id,
                            room_id = :room_id,
                            updated_at = :updated_at
                        WHERE id = :id
                    """)

                    db.execute(
                        update_sql,
                        {
                            "id": equipment_id,
                            "name": name,
                            "status": status,
                            "code": code,
                            "extracted_type": extracted_type,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "project_id": project_id,
                            "generation_id": generation_id,
                            "file_id": file_id,
                            "table_figure_id": table_figure_id,
                            "room_id": room_id,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Updated element {equipment_id} ({original_id}) in database")
                else:
                    # Insert new element using direct SQL
                    # This bypasses ORM foreign key validation
                    insert_sql = text("""
                        INSERT INTO equipments
                        (id, name, status, code, extracted_type, uploaded_drawing_type, job_id, file_id, generation_id, table_figure_id, room_id, created_at, updated_at)
                        VALUES
                        (:id, :name, :status, :code, :extracted_type, :uploaded_drawing_type, :project_id, :file_id, :generation_id, :table_figure_id, :room_id, :created_at, :updated_at)
                    """)

                    db.execute(
                        insert_sql,
                        {
                            "id": equipment_id,
                            "name": name,
                            "status": status,
                            "code": code,
                            "extracted_type": extracted_type,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "project_id": project_id,
                            "generation_id": generation_id,
                            "file_id": file_id,
                            "table_figure_id": table_figure_id,
                            "room_id": room_id,
                            "created_at": now,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Added new element {equipment_id} ({original_id}) to database: {name}")

            except Exception as e:
                db.rollback()
                logger.error(f"Error migrating element {element_data.get('id', 'unknown')} to database: {e}")
                raise  # Re-raise the exception to stop processing

        # Commit all changes at the end if no errors occurred
        db.commit()
        logger.info(f"Successfully committed {len(elements)} elements to database")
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
    """Main function to get elements from S3 and migrate them to the database."""
    logger.info("Starting element migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get elements from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get elements from S3
        elements = get_elements_from_s3(project['id'])

        if not elements:
            logger.warning(f"No elements found for project {project['id']}")
            continue

        logger.info(f"Found {len(elements)} elements for project {project['id']}")

        # Migrate elements to database
        migrate_elements_to_db(project['id'], elements)

    logger.info("Element migration complete")

if __name__ == "__main__":
    main()

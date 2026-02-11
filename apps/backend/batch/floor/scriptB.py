#!/usr/bin/env python3
"""
Script to get floor.json files from S3 and migrate them to the database.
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

# Add the parent directory to sys.path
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

def get_floors_from_s3(project_id: str) -> List[Dict[str, Any]]:
    """Get all floor JSON files for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Use the new S3 structure directly: {project_id}/extracted/floors/
        floor_prefix = f"{project_id}/extracted/floors/"

        logger.info(f"Looking for floor files in s3://{config.aws_s3_bucket_structured_data}/{floor_prefix}")

        response = s3_client.list_objects_v2(
            Bucket=config.aws_s3_bucket_structured_data,
            Prefix=floor_prefix
        )

        floor_files = []
        for obj in response.get('Contents', []):
            if obj['Key'].endswith('.json'):
                logger.info(f"Found floor file: {obj['Key']}")
                # Get the floor JSON file
                try:
                    file_obj = s3_client.get_object(
                        Bucket=config.aws_s3_bucket_structured_data,
                        Key=obj['Key']
                    )
                    floor_data = json.loads(file_obj['Body'].read().decode('utf-8'))
                    floor_files.append(floor_data)
                except Exception as e:
                    logger.error(f"Error reading floor file {obj['Key']}: {e}")

        return floor_files

    except Exception as e:
        logger.error(f"Error getting floors from S3 for project {project_id}: {e}")
        return []

def migrate_floors_to_db(project_id: str, floors: List[Dict[str, Any]]) -> None:
    """Migrate floor data to the database using direct SQL to bypass foreign key validation."""
    db = DBSession()
    try:
        for floor_data in floors:
            try:
                # Convert S3 floor ID to UUID for database
                # If the ID is already a UUID, use it as is
                original_id = floor_data['id']
                try:
                    uuid.UUID(original_id)  # Check if it's already a valid UUID
                    floor_id = original_id
                except ValueError:
                    # Generate a deterministic UUID using the shared utility function
                    floor_id = generate_deterministic_uuid(project_id, original_id)
                    logger.info(f"Generated UUID {floor_id} for floor {original_id}")

                name = floor_data['name']

                logger.info(f"Processing floor: {name}")

                # Check if floor already exists
                exists_sql = text("SELECT 1 FROM floors WHERE id = :id LIMIT 1")
                result = db.execute(exists_sql, {"id": floor_id}).first()

                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                if result:
                    # Update existing floor using direct SQL (only existing columns)
                    update_sql = text("""
                        UPDATE floors
                        SET name = :name,
                            job_id = :project_id,
                            uploaded_drawing_type = :uploaded_drawing_type,
                            updated_at = :updated_at
                        WHERE id = :id
                    """)

                    db.execute(
                        update_sql,
                        {
                            "id": floor_id,
                            "name": name,
                            "project_id": project_id,
                            "uploaded_drawing_type": floor_data.get("uploaded_drawing_type"),
                            "updated_at": now
                        }
                    )
                    logger.info(f"Updated floor {floor_id} ({original_id}) in database")
                else:
                    # Insert new floor using direct SQL (only existing columns)
                    insert_sql = text("""
                        INSERT INTO floors
                        (id, name, job_id, uploaded_drawing_type, created_at, updated_at)
                        VALUES
                        (:id, :name, :project_id, :uploaded_drawing_type, :created_at, :updated_at)
                    """)

                    db.execute(
                        insert_sql,
                        {
                            "id": floor_id,
                            "name": name,
                            "project_id": project_id,
                            "uploaded_drawing_type": floor_data.get("uploaded_drawing_type"),
                            "created_at": now,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Added new floor {floor_id} ({original_id}) to database: {name}")

                db.commit()

            except Exception as e:
                db.rollback()
                logger.error(f"Error migrating floor {floor_data.get('id', 'unknown')} to database: {e}")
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
    """Main function to get floors from S3 and migrate them to the database."""
    logger.info("Starting floor migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get floors from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get floors from S3
        floors = get_floors_from_s3(project['id'])

        if not floors:
            logger.warning(f"No floors found for project {project['id']}")
            continue

        logger.info(f"Found {len(floors)} floors for project {project['id']}")

        # Migrate floors to database
        migrate_floors_to_db(project['id'], floors)

    logger.info("Floor migration complete")

if __name__ == "__main__":
    main()

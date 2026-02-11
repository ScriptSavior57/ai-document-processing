#!/usr/bin/env python3
"""
Script to get room.json files from S3 and migrate them to the database.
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

def get_rooms_from_s3(project_id: str) -> List[Dict[str, Any]]:
    """Get all room JSON files for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Use the new S3 structure directly: {project_id}/extracted/rooms/
        room_prefix = f"{project_id}/extracted/rooms/"

        logger.info(f"Looking for room files in s3://{config.aws_s3_bucket_structured_data}/{room_prefix}")

        response = s3_client.list_objects_v2(
            Bucket=config.aws_s3_bucket_structured_data,
            Prefix=room_prefix
        )

        room_files = []
        for obj in response.get('Contents', []):
            if obj['Key'].endswith('.json'):
                logger.info(f"Found room file: {obj['Key']}")
                # Get the room JSON file
                try:
                    file_obj = s3_client.get_object(
                        Bucket=config.aws_s3_bucket_structured_data,
                        Key=obj['Key']
                    )
                    room_data = json.loads(file_obj['Body'].read().decode('utf-8'))
                    room_files.append(room_data)
                except Exception as e:
                    logger.error(f"Error reading room file {obj['Key']}: {e}")

        return room_files

    except Exception as e:
        logger.error(f"Error getting rooms from S3 for project {project_id}: {e}")
        return []

def migrate_rooms_to_db(project_id: str, rooms: List[Dict[str, Any]]) -> None:
    """Migrate room data to the database using direct SQL to bypass foreign key validation."""
    db = DBSession()
    try:
        for room_data in rooms:
            try:
                # Convert S3 room ID to UUID for database
                # If the ID is already a UUID, use it as is
                original_id = room_data['id']
                try:
                    uuid.UUID(original_id)  # Check if it's already a valid UUID
                    room_id = original_id
                except ValueError:
                    # Generate a deterministic UUID using the shared utility function
                    room_id = generate_deterministic_uuid(project_id, original_id)
                    logger.info(f"Generated UUID {room_id} for room {original_id}")

                name = room_data['name']

                # Process foreign keys if they exist
                generation_id = room_data.get('generation_id')
                file_id = room_data.get('file_id')
                floor_id = room_data.get('floor_id')

                # Convert non-UUID IDs to UUIDs if needed using the utility function
                if generation_id and not is_valid_uuid(generation_id):
                    generation_id = generate_deterministic_uuid(project_id, generation_id)

                if file_id and not is_valid_uuid(file_id):
                    file_id = generate_deterministic_uuid(project_id, file_id)

                if floor_id and not is_valid_uuid(floor_id):
                    floor_id = generate_deterministic_uuid(project_id, floor_id)

                # Extract uploaded_drawing_type from room data
                uploaded_drawing_type = room_data.get('uploaded_drawing_type')

                # Check if room already exists
                exists_sql = text("SELECT 1 FROM rooms WHERE id = :id LIMIT 1")
                result = db.execute(exists_sql, {"id": room_id}).first()

                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                if result:
                    # Update existing room using direct SQL
                    update_sql = text("""
                        UPDATE rooms
                        SET name = :name,
                            uploaded_drawing_type = :uploaded_drawing_type,
                            job_id = :project_id,
                            generation_id = :generation_id,
                            file_id = :file_id,
                            floor_id = :floor_id,
                            updated_at = :updated_at
                        WHERE id = :id
                    """)

                    db.execute(
                        update_sql,
                        {
                            "id": room_id,
                            "name": name,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "project_id": project_id,
                            "generation_id": generation_id,
                            "file_id": file_id,
                            "floor_id": floor_id,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Updated room {room_id} ({original_id}) in database")
                else:
                    # Insert new room using direct SQL
                    # This bypasses ORM foreign key validation
                    insert_sql = text("""
                        INSERT INTO rooms
                        (id, name, uploaded_drawing_type, job_id, file_id, generation_id, floor_id, created_at, updated_at)
                        VALUES
                        (:id, :name, :uploaded_drawing_type, :project_id, :file_id, :generation_id, :floor_id, :created_at, :updated_at)
                    """)

                    db.execute(
                        insert_sql,
                        {
                            "id": room_id,
                            "name": name,
                            "uploaded_drawing_type": uploaded_drawing_type,
                            "project_id": project_id,
                            "generation_id": generation_id,
                            "file_id": file_id,
                            "floor_id": floor_id,
                            "created_at": now,
                            "updated_at": now
                        }
                    )
                    logger.info(f"Added new room {room_id} ({original_id}) to database: {name}")

                db.commit()

            except Exception as e:
                db.rollback()
                logger.error(f"Error migrating room {room_data.get('id', 'unknown')} to database: {e}")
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
    """Main function to get rooms from S3 and migrate them to the database."""
    logger.info("Starting room migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get rooms from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get rooms from S3
        rooms = get_rooms_from_s3(project['id'])

        if not rooms:
            logger.warning(f"No rooms found for project {project['id']}")
            continue

        logger.info(f"Found {len(rooms)} rooms for project {project['id']}")

        # Migrate rooms to database
        migrate_rooms_to_db(project['id'], rooms)

    logger.info("Room migration complete")

if __name__ == "__main__":
    main()

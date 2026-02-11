#!/usr/bin/env python3
"""
Script to get room-to-element relation JSON files from S3 and migrate them to the database.
"""

# Try to install pymysql if it's missing
import json
import logging
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List

import boto3
from batch_config import config
from bbox_conversion import get_or_convert_contour_points, get_or_convert_points_pt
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

def is_valid_uuid(val):
    """Check if a string is a valid UUID."""
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, AttributeError):
        return False

def get_equipment_room_relations_from_s3(project_id: str) -> Dict[str, Any]:
    """Get room-to-element relation JSON files for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # New S3 structure: {project_id}/relations/room_to_element/relations.json
        relation_prefix = f"{project_id}/relations/rooms_to_elements/"

        logger.info(f"Looking for room-to-element relation files in s3://{config.aws_s3_bucket_structured_data}/{relation_prefix}")

        response = s3_client.list_objects_v2(
            Bucket=config.aws_s3_bucket_structured_data,
            Prefix=relation_prefix
        )

        for obj in response.get('Contents', []):
            if obj['Key'].endswith('.json'):
                logger.info(f"Found room-to-element relation file: {obj['Key']}")
                # Get the relation JSON file
                file_obj = s3_client.get_object(
                    Bucket=config.aws_s3_bucket_structured_data,
                    Key=obj['Key']
                )
                relation_data = json.loads(file_obj['Body'].read().decode('utf-8'))

                # Validate that this is a room-to-element relation file
                if relation_data.get("relation_type") == "room_to_element":
                    return relation_data

        logger.warning(f"No valid room-to-element relation files found for project {project_id}")
        return {}

    except Exception as e:
        logger.error(f"Error getting room-to-element relations from S3 for project {project_id}: {e}")
        return {}

def get_actual_elements_from_db(project_id: str) -> Dict[str, str]:
    """
    Get all elements in the database for a project, organized by their original ID pattern.

    Returns:
        Dictionary mapping original IDs (like "E001") to actual UUIDs in the database
    """
    db = DBSession()
    try:
        # Get all elements for this project
        elements = db.execute(
            text("SELECT id, name FROM equipments WHERE job_id = :project_id AND deleted_at IS NULL"),
            {"project_id": project_id}
        ).fetchall()

        # Create a mapping from ID pattern to actual UUIDs
        id_mapping = {}

        for element in elements:
            uuid_id = element[0]  # The actual UUID in the database
            name = element[1]     # The element name

            logger.info(f"Found element in DB: {uuid_id}, name: {name}")
            id_mapping[uuid_id] = uuid_id  # Direct mapping for actual UUIDs

        return id_mapping

    except Exception as e:
        logger.error(f"Error getting elements from database: {e}")
        return {}
    finally:
        db.close()

def get_actual_rooms_from_db(project_id: str) -> Dict[str, str]:
    """
    Get all rooms in the database for a project, organized by their original ID pattern.

    Returns:
        Dictionary mapping original IDs (like "R001") to actual UUIDs in the database
    """
    db = DBSession()
    try:
        # Get all rooms for this project
        rooms = db.execute(
            text("SELECT id, name FROM rooms WHERE job_id = :project_id AND deleted_at IS NULL"),
            {"project_id": project_id}
        ).fetchall()

        # Create a mapping from ID pattern to actual UUIDs
        id_mapping = {}

        for room in rooms:
            uuid_id = room[0]  # The actual UUID in the database
            name = room[1]     # The room name

            logger.info(f"Found room in DB: {uuid_id}, name: {name}")
            id_mapping[uuid_id] = uuid_id  # Direct mapping for actual UUIDs

        return id_mapping

    except Exception as e:
        logger.error(f"Error getting rooms from database: {e}")
        return {}
    finally:
        db.close()

def migrate_equipment_room_relations_to_db(project_id: str, relations_data: Dict[str, Any]) -> None:
    """Migrate room-to-element relation data to the database."""
    if not relations_data or 'relations' not in relations_data:
        logger.warning(f"No valid relations data found for project {project_id}")
        return

    db = DBSession()
    try:
        # First, delete existing element-room relations for this project
        # We use a direct SQL query to avoid ORM foreign key validation issues
        delete_sql = text("""
            DELETE FROM equipment_room_relation
            WHERE equipment_id IN (
                SELECT e.id FROM equipments e
                WHERE e.job_id = :project_id
            )
        """)

        db.execute(delete_sql, {"project_id": project_id})
        logger.info(f"Deleted existing element-room relations for project {project_id}")

        # Get the actual elements and rooms from the database with their UUIDs
        element_id_mapping = get_actual_elements_from_db(project_id)
        room_id_mapping = get_actual_rooms_from_db(project_id)
        logger.info(f"Found {len(element_id_mapping)} elements and {len(room_id_mapping)} rooms in the database")

        # Process each relation
        for relation in relations_data.get('relations', []):
            try:
                # New JSON format uses source_id (room) and target_id (element)
                original_room_id = relation.get('source_id')  # room ID in new format
                original_equipment_id = relation.get('target_id')  # element ID in new format
                background_image_size = relation.get('background_image_size')
                background_image_path = relation.get('background_image_path')

                # Handle batch4 output data with contour points
                contour_points_pt = relation.get('contour_points_pt')  # May be null for some relations
                bbox_pt = relation.get('bbox_pt')  # Always present in batch4 output
                points_pt = relation.get('points_pt')  # Legacy field

                if not original_room_id or not original_equipment_id:
                    logger.warning(f"Skipping relation with missing IDs: {relation}")
                    continue

                # Find the actual room ID
                room_id = None
                if is_valid_uuid(original_room_id) and original_room_id in room_id_mapping:
                    room_id = original_room_id
                else:
                    # Generate a deterministic UUID to try
                    uuid_to_try = generate_deterministic_uuid(project_id, original_room_id)
                    logger.info(f"Looking for room with ID: {uuid_to_try} (from {original_room_id})")

                    # Check if it exists in our mapping
                    if uuid_to_try in room_id_mapping:
                        room_id = uuid_to_try
                    else:
                        # Search for the room in the database directly
                        room_exists = db.execute(
                            text("SELECT id FROM rooms WHERE id = :id AND job_id = :project_id LIMIT 1"),
                            {"id": uuid_to_try, "project_id": project_id}
                        ).first()

                        if room_exists:
                            room_id = room_exists[0]
                            logger.info(f"Found room {room_id} in database")
                        else:
                            logger.warning(f"Could not find room with ID {original_room_id} or UUID {uuid_to_try}")
                            continue

                # Find the actual element ID
                equipment_id = None
                if is_valid_uuid(original_equipment_id) and original_equipment_id in element_id_mapping:
                    equipment_id = original_equipment_id
                else:
                    # Generate a deterministic UUID to try
                    uuid_to_try = generate_deterministic_uuid(project_id, original_equipment_id)
                    logger.info(f"Looking for element with ID: {uuid_to_try} (from {original_equipment_id})")

                    # Check if it exists in our mapping
                    if uuid_to_try in element_id_mapping:
                        equipment_id = uuid_to_try
                    else:
                        # Search for the element in the database directly
                        element_exists = db.execute(
                            text("SELECT id FROM equipments WHERE id = :id AND job_id = :project_id LIMIT 1"),
                            {"id": uuid_to_try, "project_id": project_id}
                        ).first()

                        if element_exists:
                            equipment_id = element_exists[0]
                            logger.info(f"Found element {equipment_id} in database")
                        else:
                            logger.warning(f"Could not find element with ID {original_equipment_id} or UUID {uuid_to_try}")
                            continue

                # Generate a unique ID for the relation
                relation_id = str(uuid.uuid4())

                # Handle field migration: use new fields if available, fallback to legacy
                # Priority for batch4 output: contour_points_pt > bbox_pt > legacy fields
                if contour_points_pt is not None or bbox_pt:
                    # Use batch4 output data with contour conversion
                    points_pt = get_or_convert_contour_points(
                        contour_points_pt=contour_points_pt,
                        bbox_pt=bbox_pt,
                        relation_name="element-room relation"
                    )
                else:
                    # Fall back to legacy conversion for older data
                    points_pt = get_or_convert_points_pt(
                        bbox_pt=bbox_pt,
                        points_pt=points_pt,
                        relation_name="element-room relation"
                    )

                # Insert the relation using direct SQL with updated field structure (contour -> points_pt)
                insert_sql = text("""
                    INSERT INTO equipment_room_relation
                    (id, equipment_id, room_id, background_image_size, background_image_path, points_pt)
                    VALUES
                    (:id, :equipment_id, :room_id, :background_image_size, :background_image_path, :points_pt)
                    ON DUPLICATE KEY UPDATE id = id
                """)

                db.execute(
                    insert_sql,
                    {
                        "id": relation_id,
                        "equipment_id": equipment_id,
                        "room_id": room_id,
                        "background_image_size": json.dumps(background_image_size) if background_image_size else None,
                        "background_image_path": background_image_path,
                        "points_pt": json.dumps(points_pt) if points_pt else None,
                    }
                )

                logger.info(f"Added element-room relation: element {equipment_id} to room {room_id} with contour/bbox and thumbnail")

            except Exception as e:
                logger.error(f"Error processing relation {relation}: {e}")

        # Commit all changes
        db.commit()
        logger.info(f"Successfully migrated {len(relations_data.get('relations', []))} element-room relations for project {project_id}")

    except Exception as e:
        db.rollback()
        logger.error(f"Error migrating element-room relations to database: {e}")
    finally:
        db.close()

def main():
    """Main function to get room-to-element relations from S3 and migrate them to the database."""
    logger.info("Starting room-to-element relation migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get room-to-element relations from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get room-to-element relations from S3
        relations_data = get_equipment_room_relations_from_s3(project['id'])

        if not relations_data:
            logger.warning(f"No room-to-element relations found for project {project['id']}")
            continue

        # Migrate room-to-element relations to database
        migrate_equipment_room_relations_to_db(project['id'], relations_data)

    logger.info("Room-to-element relation migration complete")

if __name__ == "__main__":
    main()

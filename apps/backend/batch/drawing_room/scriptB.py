#!/usr/bin/env python3
"""
Script to get drawing-to-room relation JSON files from S3 and migrate them to the database.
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

def get_drawing_room_relations_from_s3(project_id: str) -> Dict[str, Any]:
    """Get drawing-to-room relation JSON file for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Use the new S3 structure directly: {project_id}/relations/drawing_to_room/relations.json
        relations_key = f"{project_id}/relations/diagrams_to_rooms/relations.json"

        logger.info(f"Looking for drawing-to-room relations file in s3://{config.aws_s3_bucket_structured_data}/{relations_key}")

        try:
            # Get the relations JSON file
            file_obj = s3_client.get_object(
                Bucket=config.aws_s3_bucket_structured_data,
                Key=relations_key
            )
            relations_data = json.loads(file_obj['Body'].read().decode('utf-8'))
            logger.info(f"Found drawing-to-room relations data: {relations_data}")
            return relations_data
        except s3_client.exceptions.NoSuchKey:
            logger.warning(f"No drawing-to-room relations file found at s3://{config.aws_s3_bucket_structured_data}/{relations_key}")
            return {}

    except Exception as e:
        logger.error(f"Error getting drawing-to-room relations from S3 for project {project_id}: {e}")
        return {}

def get_actual_drawings_from_db(project_id: str) -> Dict[str, str]:
    """
    Get all drawings in the database for a project, organized by their original ID pattern.

    Returns:
        Dictionary mapping original IDs (like "D001") to actual UUIDs in the database
    """
    db = DBSession()
    try:
        # Get all drawings for this project
        drawings = db.execute(
            text("SELECT id, name FROM drawings WHERE job_id = :project_id AND deleted_at IS NULL"),
            {"project_id": project_id}
        ).fetchall()

        # Create a mapping from ID pattern to actual UUIDs
        id_mapping = {}

        for drawing in drawings:
            uuid_id = drawing[0]  # The actual UUID in the database
            name = drawing[1]     # The drawing name

            logger.info(f"Found drawing in DB: {uuid_id}, name: {name}")
            id_mapping[uuid_id] = uuid_id  # Direct mapping for actual UUIDs

        return id_mapping

    except Exception as e:
        logger.error(f"Error getting drawings from database: {e}")
        return {}
    finally:
        db.close()

def migrate_drawing_room_relations_to_db(project_id: str, relations_data: Dict[str, Any]) -> None:
    """Migrate drawing-to-room relation data to the database."""
    if not relations_data or 'relations' not in relations_data:
        logger.warning(f"No valid relations data found for project {project_id}")
        return

    db = DBSession()
    try:
        # First, delete existing drawing-room relations for this project
        # We use a direct SQL query to avoid ORM foreign key validation issues
        delete_sql = text("""
            DELETE FROM drawing_room_relation
            WHERE drawing_id IN (
                SELECT d.id FROM drawings d
                WHERE d.job_id = :project_id
            )
        """)

        db.execute(delete_sql, {"project_id": project_id})
        logger.info(f"Deleted existing drawing-room relations for project {project_id}")

        # Get the actual drawings from the database with their UUIDs
        drawing_id_mapping = get_actual_drawings_from_db(project_id)
        logger.info(f"Found {len(drawing_id_mapping)} drawings in the database")

        # For debugging, let's log all the drawing IDs we found
        for orig_id, actual_id in drawing_id_mapping.items():
            logger.info(f"Drawing mapping: {orig_id} -> {actual_id}")

        # Process each relation
        for relation in relations_data.get('relations', []):
            try:
                # Extract fields from the new JSON format
                original_drawing_id = relation.get('source_id')  # drawing is the source
                original_room_id = relation.get('target_id')     # room is the target
                # Handle new fields for Batch5 specification
                background_image_size = relation.get('background_image_size')
                background_image_path = relation.get('background_image_path')

                # Handle batch4 output data with contour points
                contour_points_pt = relation.get('contour_points_pt')  # May be null for some relations
                bbox_pt = relation.get('bbox_pt')  # Always present in batch4 output
                # For drawing-room relations, use points_pt directly (legacy)
                points_pt = relation.get('points_pt')
                # Legacy field support (old field names) - these should be None for drawing-room
                legacy_bbox_pt = relation.get('bbox_pt') if not bbox_pt else None  # Avoid duplication
                legacy_bbox = relation.get('bbox')
                legacy_thumbnail_path = relation.get('thumbnail_path')

                if not original_drawing_id or not original_room_id:
                    logger.warning(f"Skipping relation with missing IDs: {relation}")
                    continue

                # Convert drawing ID to UUID
                if is_valid_uuid(original_drawing_id) and original_drawing_id in drawing_id_mapping:
                    drawing_id = original_drawing_id
                else:
                    # Generate a deterministic UUID to try
                    uuid_to_try = generate_deterministic_uuid(project_id, original_drawing_id)
                    logger.info(f"Looking for drawing with ID: {uuid_to_try} (from {original_drawing_id})")

                    # Check if it exists in our mapping
                    if uuid_to_try in drawing_id_mapping:
                        drawing_id = uuid_to_try
                    else:
                        # Search for the drawing in the database directly
                        drawing_exists = db.execute(
                            text("SELECT id FROM drawings WHERE id = :id AND job_id = :project_id LIMIT 1"),
                            {"id": uuid_to_try, "project_id": project_id}
                        ).first()

                        if drawing_exists:
                            drawing_id = drawing_exists[0]
                            logger.info(f"Found drawing {drawing_id} in database")
                        else:
                            logger.warning(f"Could not find drawing with ID {original_drawing_id} or UUID {uuid_to_try}")
                            continue

                # Convert room ID to UUID if needed
                if not is_valid_uuid(original_room_id):
                    room_id = generate_deterministic_uuid(project_id, original_room_id)
                    logger.info(f"Generated UUID {room_id} for room {original_room_id}")
                else:
                    room_id = original_room_id

                # Check if room exists
                room_exists = db.execute(
                    text("SELECT 1 FROM rooms WHERE id = :id LIMIT 1"),
                    {"id": room_id}
                ).first()

                if not room_exists:
                    logger.warning(f"Room {room_id} does not exist, skipping relation")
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
                        relation_name="drawing-room relation"
                    )
                else:
                    # Fall back to legacy conversion for older data
                    points_pt = get_or_convert_points_pt(
                        bbox_pt=legacy_bbox_pt,
                        points_pt=points_pt,
                        legacy_bbox=legacy_bbox,
                        relation_name="drawing-room relation"
                    )

                # Convert legacy thumbnail_path to background_image_path if new field not available
                if not background_image_path and legacy_thumbnail_path:
                    background_image_path = legacy_thumbnail_path
                    logger.info("Using legacy thumbnail_path as background_image_path for drawing-room relation")

                # Insert the relation using direct SQL with new Batch5 fields
                insert_sql = text("""
                    INSERT INTO drawing_room_relation
                    (id, drawing_id, room_id, background_image_size, background_image_path, points_pt)
                    VALUES
                    (:id, :drawing_id, :room_id, :background_image_size, :background_image_path, :points_pt)
                    ON DUPLICATE KEY UPDATE id = id
                """)

                db.execute(
                    insert_sql,
                    {
                        "id": relation_id,
                        "drawing_id": drawing_id,
                        "room_id": room_id,
                        "background_image_size": json.dumps(background_image_size) if background_image_size else None,
                        "background_image_path": background_image_path,
                        "points_pt": json.dumps(points_pt) if points_pt else None
                    }
                )

                logger.info(f"Added drawing-room relation: drawing {drawing_id} to room {room_id}")
                if background_image_size:
                    logger.info(f"  - background_image_size: {background_image_size}")
                if background_image_path:
                    logger.info(f"  - background_image_path: {background_image_path}")
                if points_pt:
                    logger.info(f"  - points_pt: {points_pt}")

            except Exception as e:
                logger.error(f"Error processing relation {relation}: {e}")

        # Commit all changes
        db.commit()
        logger.info(f"Successfully migrated {len(relations_data.get('relations', []))} drawing-room relations for project {project_id}")

    except Exception as e:
        db.rollback()
        logger.error(f"Error migrating drawing-room relations to database: {e}")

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
    """Main function to get drawing-to-room relations from S3 and migrate them to the database."""
    logger.info("Starting drawing-to-room relation migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get drawing-to-room relations from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get drawing-to-room relations from S3
        relations_data = get_drawing_room_relations_from_s3(project['id'])

        if not relations_data:
            logger.warning(f"No drawing-to-room relations found for project {project['id']}")
            continue

        # Migrate drawing-to-room relations to database
        migrate_drawing_room_relations_to_db(project['id'], relations_data)

    logger.info("Drawing-to-room relation migration complete")

if __name__ == "__main__":
    main()

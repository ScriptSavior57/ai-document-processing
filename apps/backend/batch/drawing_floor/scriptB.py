#!/usr/bin/env python3
"""
Script to get drawing-to-floor relation JSON files from S3 and migrate them to the database.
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

# Import our batch config
from batch_config import config
from bbox_conversion import get_or_convert_points_pt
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

def get_drawing_floor_relations_from_s3(project_id: str) -> Dict[str, Any]:
    """Get drawing-to-floor relation JSON file for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Construct the S3 key for the relations file using the new structure
        # {project_id}/relations/drawings_to_floors/relations.json
        relation_key = f"{project_id}/relations/diagrams_to_floors/relations.json"

        logger.info(f"Looking for drawing-to-floor relation file at s3://{config.aws_s3_bucket_structured_data}/{relation_key}")

        # Try to get the specific relations.json file
        try:
            file_obj = s3_client.get_object(
                Bucket=config.aws_s3_bucket_structured_data,
                Key=relation_key
            )
            relation_data = json.loads(file_obj['Body'].read().decode('utf-8'))

            # Validate that this is a drawing-to-floor relation file
            if relation_data.get("relation_type") in ["diagrams_to_floors", "diagram_to_floor"]:
                logger.info(f"Found valid drawing-to-floor relation file: {relation_key}")
                return relation_data
            else:
                logger.warning(f"File {relation_key} does not contain valid drawing-to-floor relations")
                return {}

        except s3_client.exceptions.NoSuchKey:
            logger.warning(f"No relations.json file found at {relation_key}")
            return {}

    except Exception as e:
        logger.error(f"Error getting drawing-to-floor relations from S3 for project {project_id}: {e}")
        return {}

def migrate_drawing_floor_relations_to_db(project_id: str, relations_data: Dict[str, Any]) -> None:
    """Migrate drawing-to-floor relation data to the database."""
    if not relations_data or 'relations' not in relations_data:
        logger.warning(f"No valid relations data found for project {project_id}")
        return

    db = DBSession()
    try:
        logger.info("Proceeding with drawing-floor relations migration using Batch5 field structure")

        # Delete existing relations for this project to avoid duplicates
        delete_sql = text("""
            DELETE FROM drawing_floor_relation
            WHERE drawing_id IN (
                SELECT id FROM drawings WHERE job_id = :project_id
            )
        """)

        result = db.execute(delete_sql, {"project_id": project_id})
        logger.info(f"Deleted {result.rowcount} existing drawing-floor relations for project {project_id}")

        # Process each relation and insert into database
        for relation_data in relations_data.get('relations', []):
            try:
                # Handle the new JSON format: source_id/target_id
                original_drawing_id = relation_data.get('source_id')
                original_floor_id = relation_data.get('target_id')

                if not original_drawing_id or not original_floor_id:
                    logger.warning(f"Skipping relation due to missing source_id or target_id: {relation_data}")
                    continue

                # Convert old string IDs to actual database UUIDs
                # For drawings: convert "00000001" style IDs to actual drawing UUIDs
                if not is_valid_uuid(original_drawing_id):
                    # Generate deterministic UUID based on project and original ID
                    drawing_id = generate_deterministic_uuid(project_id, original_drawing_id)
                    logger.info(f"Converting drawing ID: {original_drawing_id} -> {drawing_id}")
                else:
                    drawing_id = original_drawing_id

                # For floors: convert "F001" style IDs to actual floor UUIDs
                if not is_valid_uuid(original_floor_id):
                    # Generate deterministic UUID based on project and original ID
                    floor_id = generate_deterministic_uuid(project_id, original_floor_id)
                    logger.info(f"Converting floor ID: {original_floor_id} -> {floor_id}")
                else:
                    floor_id = original_floor_id

                # Verify drawing exists in database
                drawing_exists = db.execute(
                    text("SELECT 1 FROM drawings WHERE id = :id AND job_id = :project_id LIMIT 1"),
                    {"id": drawing_id, "project_id": project_id}
                ).first()

                if not drawing_exists:
                    logger.warning(f"Drawing {drawing_id} (from {original_drawing_id}) does not exist, skipping relation")
                    continue

                # Verify floor exists in database
                floor_exists = db.execute(
                    text("SELECT 1 FROM floors WHERE id = :id LIMIT 1"),
                    {"id": floor_id}
                ).first()

                if not floor_exists:
                    logger.warning(f"Floor {floor_id} (from {original_floor_id}) does not exist, skipping relation")
                    continue

                # Handle new fields for Batch5 specification
                background_image_size = relation_data.get('background_image_size')
                background_image_path = relation_data.get('background_image_path')
                bbox_pt = relation_data.get('bbox_pt')  # Legacy field for conversion
                points_pt = relation_data.get('points_pt')  # New field
                # Legacy field support
                legacy_bbox = relation_data.get('bbox')
                legacy_thumbnail_path = relation_data.get('thumbnail_path')

                # Generate UUID for the relation
                relation_id = str(uuid.uuid4())

                # Handle field migration: use new fields if available, fallback to legacy
                # Convert bbox_pt to points_pt if needed
                points_pt = get_or_convert_points_pt(
                    bbox_pt=bbox_pt,
                    points_pt=points_pt,
                    legacy_bbox=legacy_bbox,
                    relation_name="drawing-floor relation"
                )

                # Convert legacy thumbnail_path to background_image_path if new field not available
                if not background_image_path and legacy_thumbnail_path:
                    background_image_path = legacy_thumbnail_path
                    logger.info("Using legacy thumbnail_path as background_image_path for drawing-floor relation")

                # Insert relation using updated field structure (bbox_pt -> points_pt)
                insert_sql = text("""
                    INSERT INTO drawing_floor_relation
                    (id, drawing_id, floor_id, background_image_size, background_image_path, points_pt)
                    VALUES
                    (:id, :drawing_id, :floor_id, :background_image_size, :background_image_path, :points_pt)
                """)

                db.execute(
                    insert_sql,
                    {
                        "id": relation_id,
                        "drawing_id": drawing_id,
                        "floor_id": floor_id,
                        "background_image_size": json.dumps(background_image_size) if background_image_size else None,
                        "background_image_path": background_image_path,
                        "points_pt": json.dumps(points_pt) if points_pt else None,
                    }
                )

                logger.info(f"Added drawing-floor relation: drawing {original_drawing_id}({drawing_id}) to floor {original_floor_id}({floor_id})")
                if background_image_size:
                    logger.info(f"  - background_image_size: {background_image_size}")
                if background_image_path:
                    logger.info(f"  - background_image_path: {background_image_path}")
                if points_pt:
                    logger.info(f"  - points_pt: {points_pt}")

            except Exception as e:
                logger.error(f"Error processing relation {relation_data}: {e}")

        # Commit all changes
        db.commit()
        logger.info(f"Successfully migrated {len(relations_data.get('relations', []))} drawing-floor relations for project {project_id}")

    except Exception as e:
        db.rollback()
        logger.error(f"Error migrating drawing-floor relations to database: {e}")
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
    """Main function to get drawing-to-floor relations from S3 and migrate them to the database."""
    logger.info("Starting drawing-to-floor relation migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get drawing-to-floor relations from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get drawing-to-floor relations from S3
        relations_data = get_drawing_floor_relations_from_s3(project['id'])

        if not relations_data:
            logger.warning(f"No drawing-to-floor relations found for project {project['id']}")
            continue

        # Migrate drawing-to-floor relations to database
        migrate_drawing_floor_relations_to_db(project['id'], relations_data)

    logger.info("Drawing-to-floor relation migration complete")

if __name__ == "__main__":
    main()

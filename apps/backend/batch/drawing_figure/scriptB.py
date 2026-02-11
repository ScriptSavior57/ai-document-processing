#!/usr/bin/env python3
"""
Script to get drawing-to-figure relation JSON files from S3 and migrate them to the database.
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

def is_valid_uuid(val):
    """Check if a string is a valid UUID."""
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, AttributeError):
        return False

def get_drawing_figure_relations_from_s3(project_id: str) -> Dict[str, Any]:
    """Get drawing-to-figure relation JSON files for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Construct the S3 key for the relations file using the new structure
        # {project_id}/relations/drawings_to_figures/relations.json
        relation_key = f"{project_id}/relations/diagrams_to_figures/relations.json"

        logger.info(f"Looking for drawing-to-figure relation file at s3://{config.aws_s3_bucket_structured_data}/{relation_key}")

        # Try to get the specific relations.json file
        try:
            file_obj = s3_client.get_object(
                Bucket=config.aws_s3_bucket_structured_data,
                Key=relation_key
            )
            relation_data = json.loads(file_obj['Body'].read().decode('utf-8'))

            # Validate that this is a drawing-to-figure relation file
            if relation_data.get("relation_type") in ["diagrams_to_figures", "diagram_to_figure"]:
                logger.info(f"Found valid drawing-to-figure relation file: {relation_key}")
                return relation_data
            else:
                logger.warning(f"File {relation_key} does not contain valid drawing-to-figure relations")
                return {}

        except s3_client.exceptions.NoSuchKey:
            logger.warning(f"No relations.json file found at {relation_key}")
            return {}

    except Exception as e:
        logger.error(f"Error getting drawing-to-figure relations from S3 for project {project_id}: {e}")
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

def migrate_drawing_figure_relations_to_db(project_id: str, relations_data: Dict[str, Any]) -> None:
    """Migrate drawing-to-figure relation data to the database."""
    logger.info(f"Starting migration of drawing-to-figure relations for project {project_id}")

    # Get database connection
    db = DBSession()

    try:
        # Clear existing relations for this project
        delete_sql = text("""
            DELETE dfr FROM drawing_figure_relation dfr
            JOIN drawings d ON dfr.drawing_id = d.id
            WHERE d.job_id = :project_id
        """)

        result = db.execute(delete_sql, {"project_id": project_id})
        logger.info(f"Deleted {result.rowcount} existing drawing-figure relations for project {project_id}")

        # Process each relation and insert into database
        for relation_data in relations_data.get('relations', []):
            try:
                # Handle the new JSON format: source_id/target_id (not drawing_id/figure_id)
                original_drawing_id = relation_data.get('source_id')
                original_figure_id = relation_data.get('target_id')

                if not original_drawing_id or not original_figure_id:
                    logger.warning(f"Skipping relation due to missing source_id or target_id: {relation_data}")
                    continue

                # Convert old string IDs to actual database UUIDs
                # For drawings: convert "00000734" style IDs to actual drawing UUIDs
                if not is_valid_uuid(original_drawing_id):
                    # Generate deterministic UUID based on project and original ID
                    drawing_id = generate_deterministic_uuid(project_id, original_drawing_id)
                    logger.info(f"Converting drawing ID: {original_drawing_id} -> {drawing_id}")
                else:
                    drawing_id = original_drawing_id

                # For figures: convert "FIG001", "00000001" style IDs to actual figure UUIDs
                if not is_valid_uuid(original_figure_id):
                    # Generate deterministic UUID based on project and original ID
                    figure_id = generate_deterministic_uuid(project_id, original_figure_id)
                    logger.info(f"Converting figure ID: {original_figure_id} -> {figure_id}")
                else:
                    figure_id = original_figure_id

                # Verify drawing exists in database
                drawing_exists = db.execute(
                    text("SELECT 1 FROM drawings WHERE id = :id AND job_id = :project_id LIMIT 1"),
                    {"id": drawing_id, "project_id": project_id}
                ).first()

                if not drawing_exists:
                    logger.warning(f"Drawing {drawing_id} (from {original_drawing_id}) does not exist, skipping relation")
                    continue

                # Verify figure exists in database
                figure_exists = db.execute(
                    text("SELECT 1 FROM table_figures WHERE id = :id LIMIT 1"),
                    {"id": figure_id}
                ).first()

                if not figure_exists:
                    logger.warning(f"Figure {figure_id} (from {original_figure_id}) does not exist, skipping relation")
                    continue

                # Handle bbox format conversion (top_left/bottom_right → topleft/bottomright)
                # bbox = relation_data.get('bbox')
                # if bbox and isinstance(bbox, dict):Update batch drawing_figure
                #     # Convert new format (top_left/bottom_right) to old format (topleft/bottomright) if needed
                #     if 'top_left' in bbox:
                #         bbox = {
                #             'topleft': bbox['top_left'],
                #             'bottomright': bbox['bottom_right']
                #         }

                # Handle new fields from updated DB model
                background_image_size = relation_data.get('background_image_size')
                background_image_path = relation_data.get('background_image_path')
                bbox_pt = relation_data.get('bbox_pt')
                points_pt = relation_data.get('points_pt')

                # Convert bbox_pt to points_pt if needed
                points_pt = get_or_convert_points_pt(
                    bbox_pt=bbox_pt,
                    points_pt=points_pt,
                    relation_name="drawing-figure relation"
                )

                # Handle thumbnail path (thumbnail_path -> thumbnail_img_path)
                # thumbnail_path = relation_data.get('thumbnail_path')

                # Generate UUID for the relation
                relation_id = str(uuid.uuid4())

                # Insert relation using the updated database structure
                insert_sql = text("""
                    INSERT INTO drawing_figure_relation
                    (id, drawing_id, table_figure_id, background_image_size, background_image_path, points_pt)
                    VALUES
                    (:id, :drawing_id, :table_figure_id, :background_image_size, :background_image_path, :points_pt)
                """)

                db.execute(
                    insert_sql,
                    {
                        "id": relation_id,
                        "drawing_id": drawing_id,
                        "table_figure_id": figure_id,
                        "background_image_size": json.dumps(background_image_size) if background_image_size else None,
                        "background_image_path": background_image_path,
                        "points_pt": json.dumps(points_pt) if points_pt else None,
                    }
                )

                logger.info(f"Added drawing-figure relation: drawing {original_drawing_id}({drawing_id}) to figure {original_figure_id}({figure_id})")

            except Exception as e:
                logger.error(f"Error processing relation {relation_data}: {e}")

        # Commit all changes
        db.commit()
        logger.info(f"Successfully migrated {len(relations_data.get('relations', []))} drawing-figure relations for project {project_id}")

    except Exception as e:
        db.rollback()
        logger.error(f"Error migrating drawing-figure relations to database: {e}")
    finally:
        db.close()

def main():
    """Main function to get drawing-to-figure relations from S3 and migrate them to the database."""
    logger.info("Starting drawing-to-figure relation migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get drawing-to-figure relations from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get drawing-to-figure relations from S3
        relations_data = get_drawing_figure_relations_from_s3(project['id'])

        if not relations_data:
            logger.warning(f"No drawing-to-figure relations found for project {project['id']}")
            continue

        # Migrate drawing-to-figure relations to database
        migrate_drawing_figure_relations_to_db(project['id'], relations_data)

    logger.info("Drawing-to-figure relation migration complete")

if __name__ == "__main__":
    main()

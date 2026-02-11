#!/usr/bin/env python3
"""
Script to get element-to-figure relation JSON files from S3 and migrate them to the database.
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

def is_valid_uuid(val):
    """Check if a string is a valid UUID."""
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, AttributeError):
        return False

def get_equipment_figure_relations_from_s3(project_id: str) -> Dict[str, Any]:
    """Get element-to-figure relation JSON files for a project from S3."""
    # Initialize S3 client
    s3_client = boto3.client('s3', **config.s3_client_config)

    try:
        # Use the new S3 structure directly: {project_id}/relations/elements_to_figures/relations.json
        relations_key = f"{project_id}/relations/figures_to_elements/relations.json"

        logger.info(f"Looking for element-to-figure relations file in s3://{config.aws_s3_bucket_structured_data}/{relations_key}")

        try:
            # Get the relations JSON file
            file_obj = s3_client.get_object(
                Bucket=config.aws_s3_bucket_structured_data,
                Key=relations_key
            )
            relations_data = json.loads(file_obj['Body'].read().decode('utf-8'))
            logger.info(f"Found element-to-figure relations data: {relations_data}")
            return relations_data
        except s3_client.exceptions.NoSuchKey:
            logger.warning(f"No element-to-figure relations file found at s3://{config.aws_s3_bucket_structured_data}/{relations_key}")
            return {}

    except Exception as e:
        logger.error(f"Error getting element-to-figure relations from S3 for project {project_id}: {e}")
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

def migrate_equipment_figure_relations_to_db(project_id: str, relations_data: Dict[str, Any]) -> None:
    """Migrate element-to-figure relation data to the database."""
    if not relations_data or 'relations' not in relations_data:
        logger.warning(f"No valid relations data found for project {project_id}")
        return

    db = DBSession()
    try:
        # First, delete existing element-figure relations for this project
        # We use a direct SQL query to avoid ORM foreign key validation issues
        delete_sql = text("""
            DELETE FROM equipment_figure_relation
            WHERE equipment_id IN (
                SELECT e.id FROM equipments e
                WHERE e.job_id = :project_id
            )
        """)

        db.execute(delete_sql, {"project_id": project_id})
        logger.info(f"Deleted existing element-figure relations for project {project_id}")

        # Get the actual elements from the database with their UUIDs
        element_id_mapping = get_actual_elements_from_db(project_id)
        logger.info(f"Found {len(element_id_mapping)} elements in the database")

        # For debugging, let's log all the element IDs we found
        for orig_id, actual_id in element_id_mapping.items():
            logger.info(f"Element mapping: {orig_id} -> {actual_id}")

        # Process each relation
        for relation in relations_data.get('relations', []):
            try:
                # Extract fields from the new JSON format
                original_equipment_id = relation.get('source_id')  # element is the source
                original_figure_id = relation.get('target_id')   # figure is the target
                background_image_size = relation.get('background_image_size')
                background_image_path = relation.get('background_image_path')
                bbox_pt = relation.get('bbox_pt')
                points_pt = relation.get('points_pt')

                # Convert bbox_pt to points_pt if needed
                points_pt = get_or_convert_points_pt(
                    bbox_pt=bbox_pt,
                    points_pt=points_pt,
                    relation_name="equipment-figure relation"
                )

                if not original_equipment_id or not original_figure_id:
                    logger.warning(f"Skipping relation with missing IDs: {relation}")
                    continue

                # Convert element ID to UUID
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

                # Convert figure ID to UUID if needed
                if not is_valid_uuid(original_figure_id):
                    table_figure_id = generate_deterministic_uuid(project_id, original_figure_id)
                    logger.info(f"Generated UUID {table_figure_id} for figure {original_figure_id}")
                else:
                    table_figure_id = original_figure_id

                # Check if figure exists
                figure_exists = db.execute(
                    text("SELECT 1 FROM table_figures WHERE id = :id LIMIT 1"),
                    {"id": table_figure_id}
                ).first()

                if not figure_exists:
                    logger.warning(f"Figure {table_figure_id} does not exist, skipping relation")
                    continue

                # Generate a unique ID for the relation
                relation_id = str(uuid.uuid4())

                # Insert the relation using direct SQL with new field names
                insert_sql = text("""
                    INSERT INTO equipment_figure_relation
                    (id, equipment_id, table_figure_id, background_image_size, background_image_path, points_pt)
                    VALUES
                    (:id, :equipment_id, :table_figure_id, :background_image_size, :background_image_path, :points_pt)
                    ON DUPLICATE KEY UPDATE id = id
                """)

                db.execute(
                    insert_sql,
                    {
                        "id": relation_id,
                        "equipment_id": equipment_id,
                        "table_figure_id": table_figure_id,
                        "background_image_size": json.dumps(background_image_size) if background_image_size else None,
                        "background_image_path": background_image_path,
                        "points_pt": json.dumps(points_pt) if points_pt else None
                    }
                )

                logger.info(f"Added element-figure relation: element {equipment_id} to figure {table_figure_id}")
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
        logger.info(f"Successfully migrated {len(relations_data.get('relations', []))} element-figure relations for project {project_id}")

    except Exception as e:
        db.rollback()
        logger.error(f"Error migrating element-figure relations to database: {e}")
    finally:
        db.close()

def main():
    """Main function to get element-to-figure relations from S3 and migrate them to the database."""
    logger.info("Starting element-to-figure relation migration from S3 to database...")

    # Get all projects from the database
    projects = get_projects_from_db()

    if not projects:
        logger.warning("No projects found in the database")
        return

    # For each project, get element-to-figure relations from S3 and migrate to database
    for project in projects:
        logger.info(f"Processing project {project['id']} ({project['name']})...")

        # Get element-to-figure relations from S3
        relations_data = get_equipment_figure_relations_from_s3(project['id'])

        if not relations_data:
            logger.warning(f"No element-to-figure relations found for project {project['id']}")
            continue

        # Migrate element-to-figure relations to database
        migrate_equipment_figure_relations_to_db(project['id'], relations_data)

    logger.info("Element-to-figure relation migration complete")

if __name__ == "__main__":
    main()

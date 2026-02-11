#!/usr/bin/env python3
"""
Script to get drawing-to-element relation JSON files from S3 and migrate them to the database.
"""

import json
import logging
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List

import boto3
from batch_config import config
from bbox_conversion import get_or_convert_contour_points, get_or_convert_points_pt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.models.drawing import Drawing
from app.db.models.drawing_equipment import DrawingEquipment
from app.db.models.equipment import Equipment
from app.db.models.folder import (
    Folder,  # noqa: F401 # Needed for SQLAlchemy relationships
)
from app.db.models.job import Job
from app.db.models.user import User  # noqa: F401 # Needed for SQLAlchemy relationships

# Set up Python path first
sys.path.append(str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def get_projects_from_db() -> List[Dict[str, Any]]:
    """Get all projects from the database."""
    try:
        engine = create_engine(config.db_url)
        Session = sessionmaker(bind=engine)
        session = Session()

        projects = session.query(Job).all()
        return [{"id": p.id, "name": p.name} for p in projects]
    except Exception as e:
        logger.error(f"Error getting projects from database: {e}")
        return []
    finally:
        session.close()


def is_valid_uuid(val):
    """Check if the value is a valid UUID."""
    try:
        uuid.UUID(str(val))
        return True
    except ValueError:
        return False


def get_drawing_equipment_relations_from_s3(project_id: str) -> Dict[str, Any]:
    """Get drawing element relations from S3."""
    try:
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
            logger.error("Could not connect to any S3 endpoint. Returning empty data.")
            return {}

        bucket_name = config.aws_s3_bucket_structured_data
        object_key = f"{project_id}/relations/diagrams_to_elements/relations.json"

        logger.info(f"Downloading from S3: {bucket_name}/{object_key}")

        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        content = response["Body"].read().decode("utf-8")

        data = json.loads(content)
        logger.info(f"Successfully loaded {len(data.get('relations', []))} drawing-element relations")
        return data

    except Exception as e:
        logger.error(f"Error downloading from S3: {e}")
        return {}


def get_actual_drawings_from_db(project_id: str) -> Dict[str, str]:
    """Get actual drawings from the database for the given project."""
    try:
        engine = create_engine(config.db_url)
        Session = sessionmaker(bind=engine)
        session = Session()

        drawings = session.query(Drawing).filter(
            Drawing.job_id == project_id
        ).all()

        # Map drawing IDs to their actual IDs
        drawing_mapping = {}
        for drawing in drawings:
            drawing_mapping[drawing.id] = drawing.id

        logger.info(f"Found {len(drawing_mapping)} drawings for project {project_id}")
        return drawing_mapping

    except Exception as e:
        logger.error(f"Error getting drawings from database: {e}")
        return {}
    finally:
        session.close()


def get_actual_elements_from_db(project_id: str) -> Dict[str, str]:
    """Get actual elements from the database for the given project."""
    try:
        engine = create_engine(config.db_url)
        Session = sessionmaker(bind=engine)
        session = Session()

        elements = session.query(Equipment).filter(
            Equipment.job_id == project_id
        ).all()

        # Map element IDs to their actual IDs
        element_mapping = {}
        for element in elements:
            element_mapping[element.id] = element.id

        logger.info(f"Found {len(element_mapping)} elements for project {project_id}")
        return element_mapping

    except Exception as e:
        logger.error(f"Error getting elements from database: {e}")
        return {}
    finally:
        session.close()


def migrate_drawing_equipment_relations_to_db(project_id: str, relations_data: Dict[str, Any]) -> None:
    """Migrate drawing element relations to the database."""
    try:
        engine = create_engine(config.db_url)
        Session = sessionmaker(bind=engine)
        session = Session()

        # Get actual drawing and element mappings
        drawing_mapping = get_actual_drawings_from_db(project_id)
        element_mapping = get_actual_elements_from_db(project_id)

        relations = relations_data.get("relations", [])

        created_count = 0
        skipped_count = 0
        error_count = 0

        logger.info(f"Processing {len(relations)} drawing-element relations...")

        for relation in relations:
            try:
                # Map source_id to drawing_id and target_id to equipment_id
                source_id = relation.get("source_id")
                target_id = relation.get("target_id")

                if not source_id or not target_id:
                    logger.warning("Skipping relation with missing source_id or target_id")
                    skipped_count += 1
                    continue

                # Check if drawing and element exist
                drawing_id = drawing_mapping.get(source_id)
                equipment_id = element_mapping.get(target_id)

                if not drawing_id:
                    logger.warning(f"Drawing {source_id} not found in project {project_id}")
                    skipped_count += 1
                    continue

                if not equipment_id:
                    logger.warning(f"Element {target_id} not found in project {project_id}")
                    skipped_count += 1
                    continue

                # Check if relation already exists
                existing_relation = session.query(DrawingEquipment).filter(
                    DrawingEquipment.drawing_id == drawing_id,
                    DrawingEquipment.equipment_id == equipment_id
                ).first()

                if existing_relation:
                    logger.debug(f"Relation already exists: drawing={drawing_id}, element={equipment_id}")
                    skipped_count += 1
                    continue

                # Create new relation with updated field structure (contour -> points_pt)
                # Handle batch4 output data with contour points
                contour_points_pt = relation.get('contour_points_pt')  # May be null for some relations
                bbox_pt = relation.get("bbox_pt")  # Always present in batch4 output
                points_pt = relation.get("points_pt")  # Legacy field

                # Priority for batch4 output: contour_points_pt > bbox_pt > legacy fields
                if contour_points_pt is not None or bbox_pt:
                    # Use batch4 output data with contour conversion
                    points_pt = get_or_convert_contour_points(
                        contour_points_pt=contour_points_pt,
                        bbox_pt=bbox_pt,
                        relation_name="drawing-equipment relation"
                    )
                else:
                    # Fall back to legacy conversion for older data
                    points_pt = get_or_convert_points_pt(
                        bbox_pt=bbox_pt,
                        points_pt=points_pt,
                        relation_name="drawing-equipment relation"
                    )

                new_relation = DrawingEquipment(
                    drawing_id=drawing_id,
                    equipment_id=equipment_id,
                    background_image_size=relation.get("background_image_size"),
                    background_image_path=relation.get("background_image_path"),
                    points_pt=points_pt,
                )

                session.add(new_relation)
                created_count += 1

                # Commit in batches to avoid memory issues
                if created_count % 100 == 0:
                    session.commit()
                    logger.info(f"Processed {created_count} relations...")

            except Exception as e:
                logger.error(f"Error processing relation: {e}")
                error_count += 1
                continue

        # Final commit
        session.commit()
        logger.info(f"Migration completed - Created: {created_count}, Skipped: {skipped_count}, Errors: {error_count}")

    except Exception as e:
        logger.error(f"Error migrating drawing element relations: {e}")
        session.rollback()
        raise
    finally:
        session.close()


def main():
    """Main function to process drawing element relations."""
    try:
        projects = get_projects_from_db()

        if not projects:
            logger.warning("No projects found in database")
            return

        for project in projects:
            project_id = project["id"]
            project_name = project["name"]

            logger.info(f"Processing project: {project_name} ({project_id})")

            # Get relations data from S3
            relations_data = get_drawing_equipment_relations_from_s3(project_id)

            if not relations_data:
                logger.warning(f"No relations data found for project {project_id}")
                continue

            # Migrate to database
            migrate_drawing_equipment_relations_to_db(project_id, relations_data)

            logger.info(f"Completed processing project: {project_name}")

    except Exception as e:
        logger.error(f"Error in main process: {e}")
        raise


if __name__ == "__main__":
    main()

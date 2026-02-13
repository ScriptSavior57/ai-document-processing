import json
import logging
import os
import subprocess
import sys
from typing import Any, Dict

import boto3

# Import our custom batch config instead of using dotenv directly
from batch_config import config

# Only import database modules if we're not running a standalone upload script
if len(sys.argv) <= 2 or sys.argv[2].lower() != "upload":
    # Use SQLAlchemy directly with our config instead of app.db.session
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    # Enable SQL query logging only in local environment
    enable_sql_logging = config.environment == "local"

    # Create engine and session factory from our config
    engine = create_engine(config.db_url, echo=enable_sql_logging)
    DBSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def get_db():
        """Yield db sessions similar to the app's get_db function"""
        db = DBSession()
        try:
            yield db
        finally:
            db.close()

    # Import Job model for job listing
    from app.db.models.folder import (
        Folder,  # noqa: F401 # Needed for SQLAlchemy relationships
    )
    from app.db.models.generation import BatchStatus, Generation
    from app.db.models.job import Job
    from app.db.models.user import (
        User,  # noqa: F401 # Needed for SQLAlchemy relationships
    )

# Configure logging for batch 5
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_project_job():
    """The original project listing job"""
    print("="*50)
    print("STARTING PROJECT BATCH JOB")
    print("="*50)

    # Create a database session using our config
    db = next(get_db())
    try:
        # Query the elements
        print("Querying for projects...")
        projects = db.query(Job).all()

        print("\n=== PROJECT RESULTS ===")
        print(f"Total projects found: {len(projects)}")

        if len(projects) > 0:
            print("\nProject details:")
            for idx, project in enumerate(projects, 1):
                print(f"  {idx}. ID: {project.id}")
                print(f"     Name: {project.name}")
                print()
        else:
            print("No projects found in the database.")

        print("=== END OF RESULTS ===")
    finally:
        # Make sure to close the database session
        print("\nClosing database connection...")
        db.close()

    print("\nBatch job completed successfully.")
    print("="*50)

def run_drawing_job(operation):
    """Run the drawing jobs"""
    print("="*50)
    print(f"STARTING DRAWING BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run drawing upload directly as a script to avoid DB imports
            print("Running drawing upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "drawing", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Drawing upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate drawings from S3 to DB)
            print("Running drawing migration script (scriptB)...")
            from batch.drawing.scriptB import main as drawing_main
            drawing_main()
        else:
            print(f"Unknown drawing operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nDrawing {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running drawing {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_floor_job(operation):
    """Run the floor jobs"""
    print("="*50)
    print(f"STARTING FLOOR BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run floor upload directly as a script to avoid DB imports
            print("Running floor upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "floor", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Floor upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate floors from S3 to DB)
            print("Running floor migration script (scriptB)...")
            from batch.floor.scriptB import main as floor_main
            floor_main()
        else:
            print(f"Unknown floor operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nFloor {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running floor {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_room_job(operation):
    """Run the room jobs"""
    print("="*50)
    print(f"STARTING ROOM BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run room upload directly as a script to avoid DB imports
            print("Running room upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "room", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Room upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate rooms from S3 to DB)
            print("Running room migration script (scriptB)...")
            from batch.room.scriptB import main as room_main
            room_main()
        else:
            print(f"Unknown room operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nRoom {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running room {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_figure_job(operation):
    """Run the figure jobs"""
    print("="*50)
    print(f"STARTING FIGURE BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run figure upload directly as a script to avoid DB imports
            print("Running figure upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "figure", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Figure upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate figures from S3 to DB)
            print("Running figure migration script (scriptB)...")
            from batch.figure.scriptB import main as figure_main
            figure_main()
        else:
            print(f"Unknown figure operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nFigure {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running figure {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_equipment_job(operation):
    """Run the equipement jobs"""
    print("="*50)
    print(f"STARTING EQUIPMENT BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run element upload directly as a script to avoid DB imports
            print("Running element upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "equipment", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Element upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate elements from S3 to DB)
            print("Running element migration script (scriptB)...")
            from batch.equipment.scriptB import main as element_main
            element_main()
        else:
            print(f"Unknown element operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nElement {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running element {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_drawing_floor_job(operation):
    """Run the drawing-floor relation jobs"""
    print("="*50)
    print(f"STARTING DRAWING-FLOOR RELATION BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run drawing-floor relation upload directly as a script to avoid DB imports
            print("Running drawing-floor relation upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "drawing_floor", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Drawing-floor relation upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate drawing-floor relations from S3 to DB)
            print("Running drawing-floor relation migration script (scriptB)...")
            from batch.drawing_floor.scriptB import main as drawing_floor_main
            drawing_floor_main()
        else:
            print(f"Unknown drawing-floor relation operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nDrawing-floor relation {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running drawing-floor relation {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_drawing_room_job(operation):
    """Run the drawing-room relation jobs"""
    print("="*50)
    print(f"STARTING DRAWING-ROOM RELATION BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run drawing-room relation upload directly as a script to avoid DB imports
            print("Running drawing-room relation upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "drawing_room", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Drawing-room relation upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate drawing-room relations from S3 to DB)
            print("Running drawing-room relation migration script (scriptB)...")
            from batch.drawing_room.scriptB import main as drawing_room_main
            drawing_room_main()
        else:
            print(f"Unknown drawing-room relation operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nDrawing-room relation {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running drawing-room relation {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_drawing_figure_job(operation):
    """Run the drawing-figure relation jobs"""
    print("="*50)
    print(f"STARTING DRAWING-FIGURE RELATION BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run drawing-figure relation upload directly as a script to avoid DB imports
            print("Running drawing-figure relation upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "drawing_figure", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Drawing-figure relation upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate drawing-figure relations from S3 to DB)
            print("Running drawing-figure relation migration script (scriptB)...")
            from batch.drawing_figure.scriptB import main as drawing_figure_main
            drawing_figure_main()
        else:
            print(f"Unknown drawing-figure relation operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nDrawing-figure relation {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running drawing-figure relation {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_drawing_equipment_job(operation):
    """Run the drawing-element relation jobs"""
    print("="*50)
    print(f"STARTING DRAWING-ELEMENT RELATION BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run drawing-element relation upload directly as a script to avoid DB imports
            print("Running drawing-element relation upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "drawing_equipment", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Drawing-element relation upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate drawing-element relations from S3 to DB)
            print("Running drawing-element relation migration script (scriptB)...")
            from batch.drawing_equipment.scriptB import main as drawing_equipment_main
            drawing_equipment_main()
        else:
            print(f"Unknown drawing-element relation operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nDrawing-element relation {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running drawing-element relation {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_floor_room_job(operation):
    """Run the floor-room relation jobs"""
    print("="*50)
    print(f"STARTING FLOOR-ROOM RELATION BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run floor-room relation upload directly as a script to avoid DB imports
            print("Running floor-room relation upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "floor_room", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Floor-room relation upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate floor-room relations from S3 to DB)
            print("Running floor-room relation migration script (scriptB)...")
            from batch.floor_room.scriptB import main as floor_room_main
            floor_room_main()
        else:
            print(f"Unknown floor-room relation operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nFloor-room relation {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running floor-room relation {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_equipment_room_job(operation):
    """Run the element-room relation jobs"""
    print("="*50)
    print(f"STARTING ELEMENT-ROOM RELATION BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run element-room relation upload directly as a script to avoid DB imports
            print("Running element-room relation upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "element_room", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Element-room relation upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate element-room relations from S3 to DB)
            print("Running element-room relation migration script (scriptB)...")
            from batch.equipment_room.scriptB import main as element_room_main
            element_room_main()
        else:
            print(f"Unknown element-room relation operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nElement-room relation {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running element-room relation {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_equipment_figure_job(operation):
    """Run the element-figure relation jobs"""
    print("="*50)
    print(f"STARTING ELEMENT-FIGURE RELATION BATCH JOB: {operation}")
    print("="*50)

    try:
        if operation == "upload":
            # Run element-figure relation upload directly as a script to avoid DB imports
            print("Running element-figure relation upload script (scriptA)...")
            script_path = os.path.join(os.path.dirname(__file__), "equipment_figure", "scriptA.py")
            result = subprocess.run([sys.executable, script_path], check=True)
            if result.returncode != 0:
                print(f"Element-figure relation upload script exited with code {result.returncode}")
        elif operation == "migrate":
            # Import and run script B (migrate element-figure relations from S3 to DB)
            print("Running element-figure relation migration script (scriptB)...")
            from batch.equipment_figure.scriptB import main as element_figure_main
            element_figure_main()
        else:
            print(f"Unknown element-figure relation operation: {operation}")
            print("Available operations: upload, migrate")
            return

        print(f"\nElement-figure relation {operation} job completed successfully.")
    except Exception as e:
        print(f"Error running element-figure relation {operation} job: {e}")
        import traceback
        traceback.print_exc()

    print("="*50)

def run_batch5_job(project_id: str, generation_id: str):
    """
    Batch 5: Database Import Job
    Imports structured JSON data from the new directory structure into the database.
    Updates generation status on success/failure.
    """
    print("="*50)
    print("STARTING BATCH 5 JOB - DATABASE IMPORT")
    print(f"Project ID: {project_id}")
    print(f"Generation ID: {generation_id}")
    print("="*50)

    db = next(get_db())
    success = False

    try:
        # First, update batch 5 status to TRIGGERED
        logger.info(f"Setting batch 5 status to TRIGGERED for generation {generation_id}")
        generation = db.query(Generation).filter(Generation.id == generation_id).first()

        if not generation:
            raise Exception(f"Generation with ID {generation_id} not found")

        if generation.job_id != project_id:
            raise Exception(f"Generation {generation_id} does not belong to project {project_id}")

        # Update status to TRIGGERED
        generation.update_batch_status(5, BatchStatus.TRIGGERED)
        db.commit()

        logger.info("Successfully set batch 5 status to TRIGGERED")

        # Import structured JSON data from S3
        logger.info("Starting structured data import from S3...")
        import_success = import_structured_data_from_s3(project_id, generation_id)

        if import_success:
            # Update status to SUCCESS
            logger.info("All data imported successfully. Updating batch 5 status to SUCCESS")
            generation.update_batch_status(5, BatchStatus.SUCCESS)
            db.commit()
            success = True
            print(f"\n✅ Batch 5 job completed successfully for project {project_id}, generation {generation_id}")
        else:
            raise Exception("Data import failed")

    except Exception as e:
        # Update status to FAIL
        logger.error(f"Batch 5 job failed: {e}")
        try:
            generation = db.query(Generation).filter(Generation.id == generation_id).first()
            if generation:
                generation.update_batch_status(5, BatchStatus.FAIL)
                db.commit()
                logger.info("Updated batch 5 status to FAIL")
        except Exception as update_error:
            logger.error(f"Failed to update batch 5 status to FAIL: {update_error}")

        print(f"\n❌ Batch 5 job failed for project {project_id}, generation {generation_id}: {e}")
        import traceback
        traceback.print_exc()

    finally:
        db.close()

    print("="*50)
    return success

def get_all_s3_objects(s3_client, bucket_name: str, prefix: str):
    """
    Get all objects from S3 with pagination support.
    Returns a list of all objects matching the prefix.
    """
    objects = []
    paginator = s3_client.get_paginator('list_objects_v2')
    page_iterator = paginator.paginate(Bucket=bucket_name, Prefix=prefix)

    for page in page_iterator:
        if 'Contents' in page:
            objects.extend(page['Contents'])

    return objects

def import_structured_data_from_s3(project_id: str, generation_id: str) -> bool:
    """
    Import structured JSON data from S3 into the database.
    This function imports data from the new directory structure.
    """
    try:
        # Initialize S3 client using config
        s3_client = boto3.client(
            's3',
            aws_access_key_id=config.aws_access_key_id,
            aws_secret_access_key=config.aws_secret_access_key,
            region_name=config.aws_region,
            endpoint_url=config.aws_endpoint_url
        ) if config.aws_endpoint_url else boto3.client(
            's3',
            aws_access_key_id=config.aws_access_key_id,
            aws_secret_access_key=config.aws_secret_access_key,
            region_name=config.aws_region,
        )
        bucket_name = config.aws_s3_bucket_structured_data

        logger.info(f"Connecting to S3 bucket: {bucket_name}")

        # New S3 path structure: {project_id}/extracted/ and {project_id}/relations/
        extracted_prefix = f"{project_id}/extracted/"
        relations_prefix = f"{project_id}/relations/"

        logger.info(f"Looking for extracted data at S3 path: {extracted_prefix}")
        logger.info(f"Looking for relations data at S3 path: {relations_prefix}")

        imported_count = 0

        # 📊 Pre-count file detection (with pagination)
        logger.info("🔍 === S3 File Detection Phase Started ===")
        extracted_objects = get_all_s3_objects(s3_client, bucket_name, extracted_prefix)
        logger.info(f"Found {len(extracted_objects)} total objects in extracted prefix")

        file_counts = {
            'drawings': 0, 'table_figures': 0, 'floors': 0, 'rooms': 0, 'elements': 0, 'others': 0
        }

        for obj in extracted_objects:
            if obj['Key'].endswith('.json'):
                s3_key = obj['Key']
                if '/drawings/' in s3_key:
                    file_counts['drawings'] += 1
                elif '/figures/' in s3_key:
                    file_counts['table_figures'] += 1
                elif '/floors/' in s3_key:
                    file_counts['floors'] += 1
                elif '/rooms/' in s3_key:
                    file_counts['rooms'] += 1
                elif '/elements/' in s3_key:
                    file_counts['elements'] += 1
                else:
                    file_counts['others'] += 1

        logger.info("📊 S3 Detected File Count Summary:")
        logger.info(f"📊   drawings: {file_counts['drawings']}")
        logger.info(f"📐   table_figures: {file_counts['table_figures']}")
        logger.info(f"🏢   floors: {file_counts['floors']}")
        logger.info(f"🏠   rooms: {file_counts['rooms']}")
        logger.info(f"🔧   elements: {file_counts['elements']}")
        logger.info(f"❓   others: {file_counts['others']}")
        logger.info(f"📊 Total JSON Files: {sum(file_counts.values())}")
        logger.info("🔍 === File Processing Phase Started ===")

        # Import extracted data (drawings, table_figures, floors, rooms, elements) - with pagination
        logger.info("Processing extracted data files...")
        for obj in extracted_objects:
            if obj['Key'].endswith('.json'):
                try:
                    logger.info(f"Importing extracted file: {obj['Key']}")
                    import_json_file(s3_client, bucket_name, obj['Key'], project_id, generation_id)
                    imported_count += 1
                except Exception as e:
                    logger.error(f"Failed to import {obj['Key']}: {e}")
                    raise

        # Import relations data - with pagination
        logger.info("Processing relations data files...")
        relations_objects = get_all_s3_objects(s3_client, bucket_name, relations_prefix)
        logger.info(f"Found {len(relations_objects)} total objects in relations prefix")

        for obj in relations_objects:
            if obj['Key'].endswith('.json'):
                try:
                    logger.info(f"Importing relations file: {obj['Key']}")
                    import_json_file(s3_client, bucket_name, obj['Key'], project_id, generation_id)
                    imported_count += 1
                except Exception as e:
                    logger.error(f"Failed to import {obj['Key']}: {e}")
                    raise

        # Return True if we imported at least one file, or if there's no data to import
        if imported_count > 0:
            logger.info(f"Successfully imported {imported_count} JSON files")
            return True
        else:
            logger.warning("No JSON files found to import")
            return True  # No data to import is not an error

    except Exception as e:
        logger.error(f"Error importing structured data from S3: {e}")
        return False

def import_json_file(s3_client, bucket_name: str, s3_key: str, project_id: str, generation_id: str):
    """
    Import a single JSON file from S3 into the appropriate database tables.
    """
    logger.info(f"🔍 Processing file: {s3_key}")

    # Download the JSON file from S3
    response = s3_client.get_object(Bucket=bucket_name, Key=s3_key)
    content = response['Body'].read().decode('utf-8')
    data = json.loads(content)

    # Determine the data type based on the file path or content
    file_name = s3_key.split('/')[-1]
    logger.info(f"📁 File name: {file_name}, S3 Key: {s3_key}")

    # Check if this is a relations file (should be processed differently)
    if 'relations' in s3_key and file_name == 'relations.json':
        logger.info(f"🔗 Detected relations file: {s3_key}")
        # Extract relation type from parent directory
        relation_dir = s3_key.split('/')[-2]  # e.g., "drawings_to_elements"
        logger.info(f"🔗 Relation directory: {relation_dir}")

        # Map directory name to relation_type
        relation_type_mapping = {
            'drawings_to_elements': 'drawing_element',
            'drawing_to_element': 'drawing_element',
            'diagrams_to_elements': 'drawing_element',  # Support diagrams as drawings
            'diagram_to_element': 'drawing_element',
            'drawings_to_figures': 'drawing_figure',
            'drawing_to_figure': 'drawing_figure',
            'diagrams_to_figures': 'drawing_figure',  # Support diagrams as drawings
            'diagram_to_figure': 'drawing_figure',
            'drawings_to_floors': 'drawing_floor',
            'drawing_to_floor': 'drawing_floor',
            'diagrams_to_floors': 'drawing_floor',  # Support diagrams as drawings
            'diagram_to_floor': 'drawing_floor',
            'drawings_to_rooms': 'drawing_room',
            'drawing_to_room': 'drawing_room',
            'diagrams_to_rooms': 'drawing_room',  # Support diagrams as drawings
            'diagram_to_room': 'drawing_room',
            'figures_to_elements': 'figure_element',
            'figure_to_element': 'figure_element',
            'floors_to_rooms': 'floor_room',
            'floor_to_room': 'floor_room',
            'rooms_to_elements': 'room_element',
            'room_to_element': 'room_element',
        }

        mapped_relation_type = relation_type_mapping.get(relation_dir, relation_dir)
        logger.info(f"🔗 Mapped relation type: {relation_dir} -> {mapped_relation_type}")

        # Override the relation_type in data if needed
        # if 'relation_type' not in data:
        data['relation_type'] = mapped_relation_type
        logger.info(f"🔗 Added relation_type to data: {mapped_relation_type}")

        relations_count = len(data.get('relations', []))
        logger.info(f"🔗 Relations count: {relations_count}")

        import_relation_data(data, project_id, generation_id)

    # Handle extracted entity files (FIXED: Simplified path detection)
    elif '/drawings/' in s3_key or '/diagrams/' in s3_key:
        logger.info(f"📊 Processing as DRAWING entity: {s3_key}")
        import_drawing_data(data, project_id, generation_id)
    elif '/figures/' in s3_key:
        logger.info(f"📐 Processing as FIGURE entity: {s3_key}")
        import_figure_data(data, project_id, generation_id)
    elif '/floors/' in s3_key:
        logger.info(f"🏢 Processing as FLOOR entity: {s3_key}")
        import_floor_data(data, project_id, generation_id)
    elif '/rooms/' in s3_key:
        logger.info(f"🏠 Processing as ROOM entity: {s3_key}")
        import_room_data(data, project_id, generation_id)
    elif '/elements/' in s3_key:
        logger.info(f"🔧 Processing as ELEMENT entity: {s3_key}")
        import_equipment_data(data, project_id, generation_id)
    else:
        logger.warning(f"❓ Unknown data type for file: {s3_key}")
        logger.warning(f"❓ File structure - parent dir: {s3_key.split('/')[-2]}, file name: {file_name}")
        # Log first few keys of data for debugging
        if isinstance(data, dict):
            keys = list(data.keys())[:5]
            logger.warning(f"❓ Data keys (first 5): {keys}")
        elif isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            keys = list(data[0].keys())[:5]
            logger.warning(f"❓ First item keys (first 5): {keys}")

def import_drawing_data(data: Dict[str, Any], project_id: str, generation_id: str):
    """Import drawing data using existing drawing migration logic."""
    logger.info("📊 Starting drawing data import...")
    try:
        from batch.drawing.scriptB import migrate_drawings_to_db
        # Convert single item to list if needed
        drawings = data if isinstance(data, list) else [data]
        logger.info(f"📊 Processing {len(drawings)} drawing(s)")

        # Log first drawing for debugging
        if drawings and isinstance(drawings[0], dict):
            first_drawing_keys = list(drawings[0].keys())[:5]
            logger.info(f"📊 First drawing keys: {first_drawing_keys}")

        migrate_drawings_to_db(project_id, drawings)
        logger.info(f"✅ Successfully imported {len(drawings)} drawings")
    except Exception as e:
        logger.error(f"❌ Failed to import drawing data: {e}")
        # Log more details for debugging
        if isinstance(data, dict) and 'id' not in data:
            logger.error(f"❌ Drawing data missing 'id' field. Available keys: {list(data.keys())}")
        raise

def import_floor_data(data: Dict[str, Any], project_id: str, generation_id: str):
    """Import floor data using existing floor migration logic."""
    logger.info("🏢 Starting floor data import...")
    try:
        from batch.floor.scriptB import migrate_floors_to_db
        # Convert single item to list if needed
        floors = data if isinstance(data, list) else [data]
        logger.info(f"🏢 Processing {len(floors)} floor(s)")

        # Log first floor for debugging
        if floors and isinstance(floors[0], dict):
            first_floor_keys = list(floors[0].keys())[:5]
            logger.info(f"🏢 First floor keys: {first_floor_keys}")

        migrate_floors_to_db(project_id, floors)
        logger.info(f"✅ Successfully imported {len(floors)} floors")
    except Exception as e:
        logger.error(f"❌ Failed to import floor data: {e}")
        # Log more details for debugging
        if isinstance(data, dict) and 'id' not in data:
            logger.error(f"❌ Floor data missing 'id' field. Available keys: {list(data.keys())}")
        raise

def import_room_data(data: Dict[str, Any], project_id: str, generation_id: str):
    """Import room data using existing room migration logic."""
    logger.info("🏠 Starting room data import...")
    try:
        from batch.room.scriptB import migrate_rooms_to_db
        # Convert single item to list if needed
        rooms = data if isinstance(data, list) else [data]
        logger.info(f"🏠 Processing {len(rooms)} room(s)")

        # Log first room for debugging
        if rooms and isinstance(rooms[0], dict):
            first_room_keys = list(rooms[0].keys())[:5]
            logger.info(f"🏠 First room keys: {first_room_keys}")

        migrate_rooms_to_db(project_id, rooms)
        logger.info(f"✅ Successfully imported {len(rooms)} rooms")
    except Exception as e:
        logger.error(f"❌ Failed to import room data: {e}")
        # Log more details for debugging
        if isinstance(data, dict) and 'id' not in data:
            logger.error(f"❌ Room data missing 'id' field. Available keys: {list(data.keys())}")
        raise

def import_equipment_data(data: Dict[str, Any], project_id: str, generation_id: str):
    """Import element data using existing element migration logic."""
    logger.info("🔧 Starting element data import...")
    try:
        from batch.equipment.scriptB import migrate_elements_to_db
        # Convert single item to list if needed
        elements = data if isinstance(data, list) else [data]
        logger.info(f"🔧 Processing {len(elements)} element(s)")

        # Log first element for debugging
        if elements and isinstance(elements[0], dict):
            first_equipment_keys = list(elements[0].keys())[:5]
            logger.info(f"🔧 First element keys: {first_equipment_keys}")

        migrate_elements_to_db(project_id, elements)
        logger.info(f"✅ Successfully imported {len(elements)} elements")
    except Exception as e:
        logger.error(f"❌ Failed to import element data: {e}")
        # Log more details for debugging
        if isinstance(data, dict) and 'id' not in data:
            logger.error(f"❌ Element data missing 'id' field. Available keys: {list(data.keys())}")
        raise

def import_figure_data(data: Dict[str, Any], project_id: str, generation_id: str):
    """Import figure data using existing figure migration logic."""
    logger.info("📐 Starting figure data import...")
    try:
        from batch.figure.scriptB import migrate_figures_to_db
        # Convert single item to list if needed
        table_figures = data if isinstance(data, list) else [data]
        logger.info(f"📐 Processing {len(table_figures)} table_figure(s)")

        # Log first table_figure for debugging
        if table_figures and isinstance(table_figures[0], dict):
            first_table_figure_keys = list(table_figures[0].keys())[:5]
            logger.info(f"📐 First table_figure keys: {first_table_figure_keys}")

        migrate_figures_to_db(project_id, table_figures)
        logger.info(f"✅ Successfully imported {len(table_figures)} table_figures")
    except Exception as e:
        logger.error(f"❌ Failed to import figure data: {e}")
        # Log more details for debugging
        if isinstance(data, dict) and 'id' not in data:
            logger.error(f"❌ TableFigure data missing 'id' field. Available keys: {list(data.keys())}")
        raise

def import_relation_data(data: Dict[str, Any], project_id: str, generation_id: str):
    """Import relation data based on relation type."""
    logger.info("🔗 Starting relation data import...")
    try:
        relation_type = data.get('relation_type', '')
        relations_count = len(data.get('relations', []))
        logger.info(f"🔗 Relation type: {relation_type}, Relations count: {relations_count}")

        # Skip empty relations
        if relations_count == 0:
            logger.info(f"⏭️  Skipping empty relations for type: {relation_type}")
            return

        if relation_type == 'drawing_floor':
            logger.info("🔗 Processing drawing_floor relations...")
            from batch.drawing_floor.scriptB import (
                migrate_drawing_floor_relations_to_db,
            )
            migrate_drawing_floor_relations_to_db(project_id, data)
        elif relation_type == 'drawing_room':
            logger.info("🔗 Processing drawing_room relations...")
            from batch.drawing_room.scriptB import (
                migrate_drawing_room_relations_to_db,
            )
            migrate_drawing_room_relations_to_db(project_id, data)
        elif relation_type == 'drawing_element':
            logger.info("🔗 Processing drawing_element relations...")
            from batch.drawing_equipment.scriptB import (
                migrate_drawing_equipment_relations_to_db,
            )
            migrate_drawing_equipment_relations_to_db(project_id, data)
        elif relation_type == 'drawing_figure':
            logger.info("🔗 Processing drawing_figure relations...")
            from batch.drawing_figure.scriptB import (
                migrate_drawing_figure_relations_to_db,
            )
            migrate_drawing_figure_relations_to_db(project_id, data)
        elif relation_type == 'floor_room':
            logger.info("🔗 Processing floor_room relations...")
            from batch.floor_room.scriptB import (
                migrate_floor_room_relations_to_db,
            )
            migrate_floor_room_relations_to_db(project_id, data)
        elif relation_type == 'room_element':
            logger.info("🔗 Processing room_element relations...")
            from batch.equipment_room.scriptB import (
                migrate_equipment_room_relations_to_db,
            )
            migrate_equipment_room_relations_to_db(project_id, data)
        elif relation_type == 'figure_element':
            logger.info("🔗 Processing figure_element relations...")
            from batch.equipment_figure.scriptB import (
                migrate_equipment_figure_relations_to_db,
            )
            migrate_equipment_figure_relations_to_db(project_id, data)
        else:
            logger.warning(f"❓ Unknown relation type: {relation_type}")
            return

        logger.info(f"✅ Successfully imported {relations_count} {relation_type} relations")
    except Exception as e:
        logger.error(f"❌ Failed to import relation data: {e}")
        raise

def run_upload_all_job():
    """Run all upload jobs (scriptA) for all entities"""
    print("="*50)
    print("STARTING ALL UPLOAD JOBS")
    print("="*50)

    jobs = [
        ("drawing", "upload"),
        ("floor", "upload"),
        ("room", "upload"),
        ("figure", "upload"),
        ("element", "upload"),
        ("drawing-floor", "upload"),
        ("drawing-room", "upload"),
        ("drawing-figure", "upload"),
        ("drawing-element", "upload"),
        ("floor-room", "upload"),
        ("element-room", "upload"),
        ("element-figure", "upload")
    ]

    success_count = 0
    failed_jobs = []

    for job_type, operation in jobs:
        try:
            print(f"\n--- Running {job_type} {operation} ---")

            if job_type == "drawing":
                run_drawing_job(operation)
            elif job_type == "floor":
                run_floor_job(operation)
            elif job_type == "room":
                run_room_job(operation)
            elif job_type == "figure":
                run_figure_job(operation)
            elif job_type == "element":
                run_equipment_job(operation)
            elif job_type == "drawing-floor":
                run_drawing_floor_job(operation)
            elif job_type == "drawing-room":
                run_drawing_room_job(operation)
            elif job_type == "drawing-figure":
                run_drawing_figure_job(operation)
            elif job_type == "drawing-element":
                run_drawing_equipment_job(operation)
            elif job_type == "floor-room":
                run_floor_room_job(operation)
            elif job_type == "element-room":
                run_equipment_room_job(operation)
            elif job_type == "element-figure":
                run_equipment_figure_job(operation)

            success_count += 1
            print(f"✅ {job_type} {operation} completed successfully")

        except Exception as e:
            failed_jobs.append(job_type)
            print(f"❌ {job_type} {operation} failed: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "="*50)
    print("UPLOAD ALL JOBS SUMMARY")
    print("="*50)
    print(f"Total jobs: {len(jobs)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {len(failed_jobs)}")

    if failed_jobs:
        print(f"\nFailed jobs: {', '.join(failed_jobs)}")
        return False

    print("\n✅ All upload jobs completed successfully!")
    return True

def main():
    """Main entry point that dispatches to different jobs based on arguments"""
    # Check for command-line arguments
    if len(sys.argv) > 1:
        job_type = sys.argv[1].lower()

        # Handle upload-all job
        if job_type == "upload-all":
            run_upload_all_job()
            return

        # Handle batch 5 (database import) job
        if job_type == "batch5":
            if len(sys.argv) < 4:
                print("Error: batch5 job requires project_id and generation_id parameters")
                print("Usage: python job.py batch5 <project_id> <generation_id>")
                print("")
                print("Example:")
                print("  python job.py batch5 P00001 G12345")
                print("")
                print("Docker Usage:")
                print("  docker-compose run batch5 python batch/job.py batch5 <project_id> <generation_id>")
                print("  docker-compose run db-importer python batch/job.py batch5 <project_id> <generation_id>")
                print("")
                print("Description:")
                print("  Batch 5 imports structured JSON data from the new directory structure into the database.")
                print("  It reads data from S3 paths: {project_id}/extracted/ and {project_id}/relations/")
                print("  Updates generation status: TRIGGERED -> SUCCESS/FAIL")
                return

            project_id = sys.argv[2]
            generation_id = sys.argv[3]

            # Handle help request
            if project_id.lower() == "help" or generation_id.lower() == "help":
                print("=== BATCH 5: Database Import Job ===")
                print("")
                print("Description:")
                print("  Imports structured JSON data from the new directory structure into the database")
                print("  Updates generation status during the process")
                print("")
                print("Usage:")
                print("  python job.py batch5 <project_id> <generation_id>")
                print("")
                print("Parameters:")
                print("  project_id     - Project ID (e.g., P00001)")
                print("  generation_id  - Generation ID (e.g., G12345)")
                print("")
                print("Docker Usage:")
                print("  docker-compose run batch5 python batch/job.py batch5 P00001 G12345")
                print("  docker-compose run db-importer python batch/job.py batch5 P00001 G12345")
                print("")
                print("Data Source:")
                print("  S3 Paths: {project_id}/extracted/ and {project_id}/relations/")
                print("")
                print("Status Updates:")
                print("  - Sets batch_5_status to TRIGGERED at start")
                print("  - Sets batch_5_status to SUCCESS if import succeeds")
                print("  - Sets batch_5_status to FAIL if import fails")
                return

            run_batch5_job(project_id, generation_id)
            return

        # Handle drawing jobs
        if job_type == "drawing":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_drawing_job(operation)
            return

        # Handle floor jobs
        if job_type == "floor":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_floor_job(operation)
            return

        # Handle room jobs
        if job_type == "room":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_room_job(operation)
            return

        # Handle figure jobs
        if job_type == "figure":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_figure_job(operation)
            return

        # Handle element jobs
        if job_type == "element":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_equipment_job(operation)
            return

        # Handle drawing-floor relation jobs
        if job_type == "drawing-floor":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_drawing_floor_job(operation)
            return

        # Handle drawing-room relation jobs
        if job_type == "drawing-room":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_drawing_room_job(operation)
            return

        # Handle drawing-figure relation jobs
        if job_type == "drawing-figure":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_drawing_figure_job(operation)
            return

        # Handle drawing-element relation jobs
        if job_type == "drawing-element":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_drawing_equipment_job(operation)
            return

        # Handle floor-room relation jobs
        if job_type == "floor-room":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_floor_room_job(operation)
            return

        # Handle element-room relation jobs
        if job_type == "element-room":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_equipment_room_job(operation)
            return

        # Handle element-figure relation jobs
        if job_type == "element-figure":
            operation = "migrate"  # Default operation
            if len(sys.argv) > 2:
                operation = sys.argv[2].lower()
            run_equipment_figure_job(operation)
            return

        # Add more job types as needed

        print(f"Unknown job type: {job_type}")
        print("Available job types: project, batch5, drawing, floor, room, figure, element, drawing-floor, drawing-room, drawing-figure, drawing-element, floor-room, element-room, element-figure")
        return

    # No arguments provided - check for AWS Batch parameters
    # AWS Batch passes parameters as environment variables
    # Try multiple naming conventions for better compatibility
    project_id = (os.environ.get('project_id') or
                  os.environ.get('PROJECT_ID') or
                  os.environ.get('projectId'))

    generation_id = (os.environ.get('generation_id') or
                     os.environ.get('GENERATION_ID') or
                     os.environ.get('generationId'))

    if project_id and generation_id:
        # This is a Batch 5 job with AWS Batch parameters
        print("Running Batch 5 job with AWS Batch parameters")
        print(f"Project ID from env: {project_id}")
        print(f"Generation ID from env: {generation_id}")
        run_batch5_job(project_id, generation_id)
        return

    # Default job if no arguments or environment variables provided
    print("No batch5 parameters found in command line or environment variables")
    print("Running default project job...")
    run_project_job()

if __name__ == "__main__":
    main()

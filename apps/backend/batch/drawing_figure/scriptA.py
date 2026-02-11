#!/usr/bin/env python3
"""
Script to upload drawing-to-figure relation JSON files to localstack S3.
Uses static project ID from seed data without date prefix.
"""

import json
import logging

# Import our batch config
import sys
from pathlib import Path

import boto3
from batch_config import config

sys.path.append(str(Path(__file__).resolve().parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Project IDs from seed data
PROJECT_IDS = [
    "aaf9ed74-a217-466e-9c3c-a8158593a930",  # Project 01
    "e0391b44-8406-4412-8e3d-86108fd3bf19"   # Project 02
]

def upload_drawing_figure_relations_to_s3():
    """Upload drawing-to-figure relation JSON files to S3 bucket."""
    # Initialize S3 client
    endpoint_url = config.aws_endpoint_url.strip()
    logger.info(f"Original endpoint URL: {endpoint_url}")

    # Try different endpoint URLs
    endpoint_urls = [
        endpoint_url,
        endpoint_url.replace('localstack', 'host.docker.internal'),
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
        logger.error("Could not connect to any S3 endpoint. Aborting.")
        return

    # S3 bucket name from config
    bucket_name = config.aws_s3_bucket_structured_data.strip()
    logger.info(f"Using bucket name: {bucket_name}")

    # Check if bucket exists, create if not
    try:
        s3_client.head_bucket(Bucket=bucket_name)
        logger.info(f"Bucket {bucket_name} exists.")
    except Exception:
        logger.info(f"Creating bucket {bucket_name}...")
        try:
            s3_client.create_bucket(Bucket=bucket_name)

            # Apply CORS policy
            s3_client.put_bucket_cors(
                Bucket=bucket_name,
                CORSConfiguration={
                    'CORSRules': [
                        {
                            'AllowedOrigins': ['*'],
                            'AllowedMethods': ['GET', 'PUT', 'POST', 'DELETE', 'HEAD'],
                            'AllowedHeaders': ['*'],
                            'ExposeHeaders': ['ETag'],
                            'MaxAgeSeconds': 3000
                        }
                    ]
                }
            )
        except Exception as bucket_error:
            logger.error(f"Error creating bucket: {bucket_error}")
            logger.info("Trying to continue assuming bucket exists...")

    # Path to drawing-to-figure relation JSON files - check multiple possible locations
    possible_paths = [
        # Docker path
        Path('/app/relations/drawings_to_figures'),
        # Original path
        Path(__file__).parent.parent / "files" / "relations" / "drawings_to_figures",
        # Relative path from script location
        Path(__file__).parent.parent / "files" / "relations" / "drawings_to_figures",
        # Current directory + relative path
        Path.cwd() / "batch" / "files" / "relations" / "drawings_to_figures",
        # Other possible paths
        Path('./relations/drawings_to_figures'),
        Path('./batch/files/relations/drawings_to_figures'),
        Path('/app/batch/files/relations/drawings_to_figures')
    ]

    # Debug: print all possible paths
    logger.info("Checking the following paths for drawing-to-figure relation JSON files:")
    for i, path in enumerate(possible_paths):
        logger.info(f"  Path {i+1}: {path} (exists: {path.exists()})")

    relations_dir = None
    for path in possible_paths:
        if path.exists():
            relations_dir = path
            logger.info(f"Found drawing-to-figure relation files at: {relations_dir}")
            break

    if not relations_dir:
        logger.error("Could not find drawing-to-figure relation JSON files in any expected location.")
        return

    # List files in the directory
    relation_files = list(relations_dir.glob("*.json"))
    logger.info(f"Found {len(relation_files)} relation JSON files: {[f.name for f in relation_files]}")

    if not relation_files:
        logger.error("No relation JSON files found in the directory.")
        return

    # Upload each relation JSON file for each project
    for project_id in PROJECT_IDS:
        logger.info(f"Uploading drawing-to-figure relation files for project {project_id}...")

        for relation_file in relation_files:
            try:
                with open(relation_file, 'r') as f:
                    relation_data = json.load(f)

                # Validate that this is a drawing-to-figure relation file
                if relation_data.get("relation_type") not in ["drawings_to_figures", "drawing_to_figure"]:
                    logger.warning(f"Skipping {relation_file.name} as it's not a drawing-to-figure relation file")
                    continue

                # Log the structure of the relation data for debugging
                logger.info(f"Processing relation file {relation_file.name} with {len(relation_data.get('relations', []))} relations")

                # Construct S3 key following the new structure:
                # {project_id}/relations/drawings_to_figures/relations.json
                s3_key = f"{project_id}/relations/drawings_to_figures/{relation_file.name}"

                # Upload to S3
                s3_client.put_object(
                    Bucket=bucket_name,
                    Key=s3_key,
                    Body=json.dumps(relation_data, ensure_ascii=False),
                    ContentType='application/json'
                )

                logger.info(f"Uploaded {relation_file.name} to s3://{bucket_name}/{s3_key}")
            except Exception as e:
                logger.error(f"Error uploading {relation_file.name}: {e}")

# Direct execution if run as a script
if __name__ == "__main__":
    try:
        logger.info("Starting drawing-to-figure relation JSON upload to S3...")
        logger.info(f"Current working directory: {Path.cwd()}")
        logger.info(f"Script directory: {Path(__file__).parent.absolute()}")
        upload_drawing_figure_relations_to_s3()
        logger.info("Upload complete.")
    except Exception as e:
        logger.error(f"Unhandled exception: {e}")
        import traceback
        traceback.print_exc()

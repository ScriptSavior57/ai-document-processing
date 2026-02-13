#!/usr/bin/env python3
"""
Script to upload figure JSON files to localstack S3.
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

def upload_figures_to_s3():
    """Upload figure JSON files to S3 bucket."""
    # Initialize S3 client
    endpoint_url = config.aws_endpoint_url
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
            logger.info(f"Trying to connect to S3 endpoint: {url}")
            s3_client = boto3.client(
                's3',
                endpoint_url=url,
                aws_access_key_id=config.aws_access_key_id,
                aws_secret_access_key=config.aws_secret_access_key,
                region_name=config.aws_region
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
    bucket_name = config.aws_s3_bucket_structured_data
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

    # Path to figure JSON files - check multiple possible locations
    possible_paths = [
        # Docker path
        Path('/app/figures'),
        # Original path
        Path(__file__).parent.parent / "files" / "extracted" / "figures",
        # Relative path from script location
        Path(__file__).parent.parent / "files" / "extracted" / "figures",
        # Current directory + relative path
        Path.cwd() / "batch" / "files" / "extracted" / "figures",
        # Other possible paths
        Path('./figures'),
        Path('./batch/files/extracted/figures'),
        Path('/app/batch/files/extracted/figures')
    ]

    # Debug: print all possible paths
    logger.info("Checking the following paths for figure JSON files:")
    for i, path in enumerate(possible_paths):
        logger.info(f"  Path {i+1}: {path} (exists: {path.exists()})")

    figures_dir = None
    for path in possible_paths:
        if path.exists():
            figures_dir = path
            logger.info(f"Found figure files at: {figures_dir}")
            break

    if not figures_dir:
        logger.error("Could not find figure JSON files in any expected location.")
        # Try to create a test file if none exists
        test_dir = Path('/app/batch/files/extracted/figures')
        try:
            if not test_dir.exists():
                logger.info(f"Creating test directory at {test_dir}")
                test_dir.mkdir(parents=True, exist_ok=True)

            test_file = test_dir / "test_figure.json"
            if not test_file.exists():
                logger.info(f"Creating test figure file at {test_file}")
                with open(test_file, 'w') as f:
                    json.dump({
                        "id": "TEST001",
                        "name": "Test Figure",
                        "extracted_type": "Legend",
                        "uploaded_drawing_type": "drawing",
                        "column_with_code": "Col1",
                        "columns": ["Col1", "Col2"],
                        "records": [{"cells": ["A", "B"]}]
                    }, f)
                figures_dir = test_dir
        except Exception as e:
            logger.error(f"Failed to create test file: {e}")
            return

    # List files in the directory
    figure_files = list(figures_dir.glob("*.json"))
    logger.info(f"Found {len(figure_files)} figure JSON files: {[f.name for f in figure_files]}")

    if not figure_files:
        logger.error("No figure JSON files found in the directory.")
        return

    # Upload each figure JSON file for each project
    for project_id in PROJECT_IDS:
        logger.info(f"Uploading figure files for project {project_id}...")

        for figure_file in figure_files:
            try:
                with open(figure_file, 'r') as f:
                    figure_data = json.load(f)

                # Construct S3 key following the new structure:
                # {project_id}/extracted/figures/{figure_id}.json
                figure_id = figure_data.get("id")
                s3_key = f"{project_id}/extracted/figures/{figure_id}.json"

                # Upload to S3
                s3_client.put_object(
                    Bucket=bucket_name,
                    Key=s3_key,
                    Body=json.dumps(figure_data, ensure_ascii=False),
                    ContentType='application/json'
                )

                logger.info(f"Uploaded {figure_file.name} to s3://{bucket_name}/{s3_key}")
            except Exception as e:
                logger.error(f"Error uploading {figure_file.name}: {e}")

# Direct execution if run as a script
if __name__ == "__main__":
    try:
        logger.info("Starting figure JSON upload to S3...")
        logger.info(f"Current working directory: {Path.cwd()}")
        logger.info(f"Script directory: {Path(__file__).parent.absolute()}")
        upload_figures_to_s3()
        logger.info("Upload complete.")
    except Exception as e:
        logger.error(f"Unhandled exception: {e}")
        import traceback
        traceback.print_exc()

#!/usr/bin/env python3
"""
Test script to verify S3 bucket functionality with the updated drawing-figure relation fields.
Tests the new DB model fields: background_image_size, background_image_path, and points_pt.
"""

import json
import logging
import sys
from pathlib import Path

import boto3

# Add the parent directory to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    from batch_config import config
except ImportError:
    # If batch_config is not available, we'll handle it in the functions
    config = None

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_s3_connection():
    """Test S3 connection and bucket access."""
    logger.info("Testing S3 connection...")

    # Try different endpoint URLs
    endpoint_urls = [
        "http://localhost:4566",  # LocalStack
        "http://localstack:4566",  # Docker LocalStack
        "http://127.0.0.1:4566",  # Alternative localhost
    ]

    s3_client = None
    connected = False

    for url in endpoint_urls:
        try:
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

    if not connected:
        logger.error("Could not connect to any S3 endpoint.")
        return None

    return s3_client

def test_bucket_operations(s3_client):
    """Test bucket operations."""
    bucket_name = config.aws_s3_bucket_structured_data.strip()
    logger.info(f"Testing bucket operations for: {bucket_name}")

    # Check if bucket exists, create if not
    try:
        s3_client.head_bucket(Bucket=bucket_name)
        logger.info(f"Bucket {bucket_name} exists.")
    except Exception:
        logger.info(f"Creating bucket {bucket_name}...")
        try:
            s3_client.create_bucket(Bucket=bucket_name)
            logger.info(f"Successfully created bucket {bucket_name}")
        except Exception as e:
            logger.error(f"Error creating bucket: {e}")
            return False

    return True

def test_upload_drawing_figure_relation():
    """Test uploading a drawing-figure relation with new fields."""
    s3_client = test_s3_connection()
    if not s3_client:
        return False

    if not test_bucket_operations(s3_client):
        return False

    # Create test data with new fields matching updated DB model
    test_data = {
        "relation_type": "drawing_to_figure",
        "created_at": "2025-07-04T17:30:00+09:00",
        "relations": [
            {
                "source_id": "FIG001",
                "target_id": "00000734",
                "bbox": {
                    "top_left": {"x": 183.39, "y": 347.97},
                    "bottom_right": {"x": 9730.98, "y": 6366.06}
                },
                "thumbnail_path": "P00001/extracted/figures/thumbnails/00000734.png",
                "background_image_size": {
                    "width": 1920,
                    "height": 1080
                },
                "background_image_path": "P00001/extracted/drawings/backgrounds/00000734.jpg",
                "points_pt": [183.39, 347.97, 9730.98, 347.97, 9730.98, 6366.06, 183.39, 6366.06]
            }
        ]
    }

    # Upload test data
    bucket_name = config.aws_s3_bucket_structured_data.strip()
    test_key = "TEST_PROJECT/relations/drawings_to_figures/relations.json"

    try:
        s3_client.put_object(
            Bucket=bucket_name,
            Key=test_key,
            Body=json.dumps(test_data, indent=2),
            ContentType='application/json'
        )
        logger.info(f"Successfully uploaded test data to s3://{bucket_name}/{test_key}")

        # Verify upload by downloading
        response = s3_client.get_object(Bucket=bucket_name, Key=test_key)
        downloaded_data = json.loads(response['Body'].read().decode('utf-8'))

        # Verify new fields are present (matching updated DB model)
        relation = downloaded_data['relations'][0]
        required_fields = ['background_image_size', 'background_image_path', 'points_pt']

        for field in required_fields:
            if field not in relation:
                logger.error(f"Missing required field: {field}")
                return False
            logger.info(f"✓ Field '{field}' present with value: {relation[field]}")

        # Validate points_pt is a 1-dimensional array
        points_pt = relation['points_pt']
        if not isinstance(points_pt, list) or len(points_pt) % 2 != 0:
            logger.error(f"points_pt should be a 1-dimensional array with even number of elements (x,y pairs), got: {points_pt}")
            return False

        logger.info(f"✓ points_pt is valid 1D array with {len(points_pt)} coordinates ({len(points_pt)//2} points)")
        logger.info("✓ All new fields are present and correctly uploaded!")

        # Clean up test data
        s3_client.delete_object(Bucket=bucket_name, Key=test_key)
        logger.info("✓ Test data cleaned up successfully")

        return True

    except Exception as e:
        logger.error(f"Error during upload test: {e}")
        return False

def main():
    """Main test function."""
    logger.info("Starting S3 bucket test for drawing-figure relations with updated DB model fields...")

    if test_upload_drawing_figure_relation():
        logger.info("✅ S3 bucket test PASSED - All updated DB model fields are supported!")
        return 0
    else:
        logger.error("❌ S3 bucket test FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())

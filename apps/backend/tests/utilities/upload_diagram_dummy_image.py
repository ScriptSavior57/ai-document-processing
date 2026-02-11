#!/usr/bin/env python3
"""
Script to upload a dummy drawing image to S3 for testing.
"""

import logging
import sys
from pathlib import Path
import boto3
from PIL import Image, ImageDraw, ImageFont
import io

# Add the app directory to sys.path
sys.path.append(str(Path(__file__).resolve().parent / "app"))

from core.config import get_config

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_dummy_image(width=2000, height=1414):
    """Create a dummy drawing image with some basic elements."""
    # Create a white background image
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw a border
    draw.rectangle([0, 0, width-1, height-1], outline='black', width=5)
    
    # Draw some dummy elements
    # Title
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 60)
    except:
        font = ImageFont.load_default()
    
    draw.text((50, 50), "DUMMY DRAWING", fill='black', font=font)
    draw.text((50, 120), "Test Image for Development", fill='gray', font=font)
    
    # Draw some rectangles to simulate drawing elements
    # Blue rectangles for figures
    draw.rectangle([100, 200, 400, 300], outline='blue', fill='lightblue', width=3)
    draw.text((110, 220), "Figure 1", fill='black')
    
    draw.rectangle([500, 200, 800, 300], outline='blue', fill='lightblue', width=3)
    draw.text((510, 220), "Figure 2", fill='black')
    
    draw.rectangle([900, 200, 1200, 300], outline='blue', fill='lightblue', width=3)
    draw.text((910, 220), "Figure 3", fill='black')
    
    # Purple rectangles for elements
    draw.rectangle([100, 400, 300, 500], outline='purple', fill='lavender', width=3)
    draw.text((110, 420), "Element 1", fill='black')
    
    draw.rectangle([400, 400, 600, 500], outline='purple', fill='lavender', width=3)
    draw.text((410, 420), "Element 2", fill='black')
    
    # Add grid lines
    for i in range(0, width, 100):
        draw.line([(i, 0), (i, height)], fill='lightgray', width=1)
    for i in range(0, height, 100):
        draw.line([(0, i), (width, i)], fill='lightgray', width=1)
    
    return img

def upload_drawing_image():
    """Upload dummy drawing image to S3."""
    config = get_config()
    
    # Initialize S3 client
    if config.environment == "local":
        s3_client = boto3.client(
            's3',
            endpoint_url=config.aws.endpoint_url,
            aws_access_key_id=config.aws.access_key_id,
            aws_secret_access_key=config.aws.secret_access_key,
            region_name=config.aws.region
        )
    else:
        s3_client = boto3.client(
            's3',
            region_name=config.aws.region,
            aws_access_key_id=config.aws.access_key_id,
            aws_secret_access_key=config.aws.secret_access_key
        )
    
    bucket_name = config.aws.s3_bucket_structured_data
    logger.info(f"Using bucket: {bucket_name}")
    
    # Create dummy image
    logger.info("Creating dummy drawing image...")
    img = create_dummy_image()
    
    # Convert to bytes
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    # Target drawing IDs for testing
    drawing_ids = [
        "000dcbd8-7d1f-4e65-992c-c216cea89c13",  # The one we're testing
        "2207e4ec-ab84-48dc-8272-a25b9fc9b460",  # The one with elements
    ]
    
    project_ids = [
        "e80bf2ba-6b1e-4ba5-9300-04d76dce13cc",  # Project 3
        "aaf9ed74-a217-466e-9c3c-a8158593a930",  # Project 1
    ]
    
    # Upload for each combination
    for project_id in project_ids:
        for drawing_id in drawing_ids:
            s3_key = f"{project_id}/extracted/drawings/thumbnails/{drawing_id}.png"
            
            try:
                # Reset buffer position
                img_buffer.seek(0)
                
                s3_client.put_object(
                    Bucket=bucket_name,
                    Key=s3_key,
                    Body=img_buffer.getvalue(),
                    ContentType='image/png'
                )
                
                logger.info(f"✅ Uploaded dummy image to s3://{bucket_name}/{s3_key}")
            except Exception as e:
                logger.error(f"❌ Failed to upload {s3_key}: {e}")

if __name__ == "__main__":
    upload_drawing_image() 
import os
from datetime import datetime

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

from app.core.config import get_config

load_dotenv()

AWS_ACCESS_KEY = get_config().aws.access_key_id
AWS_SECRET_KEY = get_config().aws.secret_access_key
BUCKET = get_config().aws.s3_bucket_name

# Hardcoded UUID for testing
PROJECT_ID =os.getenv('PROJECT_ID')

DATE_PREFIX = datetime.today().strftime('%Y-%m-%d')
LOCAL_BASE_DIR = 'files'

# Initialize boto3 session
session = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
)
s3 = session.client('s3')

def get_s3_subfolder(filename: str) -> str:
    lower_name = filename.lower()

    if lower_name.endswith('.png'):
        if 'drawings_to_figures' in lower_name:
            return 'thumbnail_images/drawings_to_figures'
        elif 'figures_to_elements' in lower_name:
            return 'thumbnail_images/figures_to_elements'
        elif 'drawings_to_elements' in lower_name:
            return 'thumbnail_images/drawings_to_elements'
        else:
            return 'thumbnail_images/others'

    if '_to_' in lower_name:
        if 'drawings_to_floors' in lower_name:
            return 'relations/drawings_to_floors'
        elif 'drawings_to_rooms' in lower_name:
            return 'relations/drawings_to_rooms'
        elif 'floors_to_rooms' in lower_name:
            return 'relations/floors_to_rooms'
        elif 'rooms_to_elements' in lower_name:
            return 'relations/rooms_to_elements'
        elif 'drawings_to_figures' in lower_name:
            return 'relations/drawings_to_figures'
        elif 'figures_to_elements' in lower_name:
            return 'relations/figures_to_elements'
        elif 'drawings_to_elements' in lower_name:
            return 'relations/drawings_to_elements'
        else:
            return 'relations/others'

    if 'drawing' in lower_name:
        return 'extracted/drawings'
    elif 'figure' in lower_name:
        return 'extracted/figures'
    elif 'floor' in lower_name:
        return 'extracted/floors'
    elif 'room' in lower_name:
        return 'extracted/rooms'
    elif 'element' in lower_name:
        return 'extracted/elements'
    elif lower_name == 'metadata.json':
        return '.'
    else:
        return 'extracted/others'



def upload_file(local_path, s3_key):
    try:
        s3.upload_file(local_path, BUCKET, s3_key)
        print(f"✅ Uploaded {local_path} → s3://{BUCKET}/{s3_key}")
    except ClientError as e:
        print(f"❌ Failed to upload {local_path}: {e}")

def main():
    if not (AWS_ACCESS_KEY and AWS_SECRET_KEY and BUCKET):
        print("❌ Missing required AWS environment variables. Please check your .env file.")
        return

    for root, dirs, files in os.walk(LOCAL_BASE_DIR):
        for file_name in files:
            local_file_path = os.path.join(root, file_name)
            subfolder = get_s3_subfolder(file_name)

            if subfolder == '.':
                s3_key = f"{DATE_PREFIX}/{PROJECT_ID}/{file_name}"
            else:
                s3_key = f"{DATE_PREFIX}/{PROJECT_ID}/{subfolder}/{file_name}"

            upload_file(local_file_path, s3_key)

if __name__ == '__main__':
    main()

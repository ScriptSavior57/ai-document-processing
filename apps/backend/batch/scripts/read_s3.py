import json
from io import BytesIO, StringIO

import boto3
import pandas as pd
import PyPDF2

from app.core.config import get_config
from app.db.models.job import Job
from app.db.session import get_db

s3 = boto3.client('s3')
BUCKET_NAME = get_config().aws.s3_bucket_name


def list_files(bucket_name, prefix=""):
    response = s3.list_objects_v2(Bucket=bucket_name, Prefix=prefix)
    files = []
    if 'Contents' in response:
        for obj in response['Contents']:
            files.append(obj['Key'])
    return files


def parse_pdf(content_bytes):
    # Read PDF bytes and extract text
    pdf_reader = PyPDF2.PdfReader(BytesIO(content_bytes))
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text


def get_response_and_insert(bucket_name, file_key):
    response = s3.get_object(Bucket=bucket_name, Key=file_key)
    content_bytes = response['Body'].read()

    # Detect file extension
    if file_key.endswith('.csv'):
        content_str = content_bytes.decode('utf-8')
        df = pd.read_csv(StringIO(content_str))
    elif file_key.endswith('.json'):
        content_str = content_bytes.decode('utf-8')
        # If JSON is a list of projects:
        data = json.loads(content_str)
        df = pd.json_normalize(data)  # Convert JSON to DataFrame
    elif file_key.endswith('.pdf'):
        text = parse_pdf(content_bytes)
        print("Extracted text from PDF:\n", text)
        # Here you need to parse text manually depending on your PDF structure
        # For demo, we stop here since parsing PDF to structured data is custom
        return
    else:
        print("Unsupported file format.")
        return

    db = next(get_db())
    for _, row in df.iterrows():
        # Adjust to your Job model's fields; assuming it has 'name'
        job = Job(name=row['name'])
        db.add(job)

    db.commit()
    db.close()

    print(f"{len(df)} project(s) inserted into the database.")


def main():
    print("Listing files in S3 bucket...")
    files = list_files(BUCKET_NAME)

    if not files:
        print("No files found in the bucket.")
        return

    print("\nFiles found:")
    for idx, file in enumerate(files, start=1):
        print(f"{idx}. {file}")

    choice = int(input("\nEnter the number of the file you want to process: "))
    if choice < 1 or choice > len(files):
        print("Invalid choice. Exiting.")
        return

    selected_file = files[choice - 1]
    print(f"\nYou selected: {selected_file}")

    get_response_and_insert(BUCKET_NAME, selected_file)


if __name__ == "__main__":
    main()

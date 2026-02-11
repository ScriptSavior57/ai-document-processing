# apps/backend/app/infrastructure/storage/s3_file_storage_impl.py
import json
import logging
import uuid
from io import BytesIO
from typing import List, Optional

import boto3
from botocore.exceptions import ClientError
from fastapi import UploadFile

from app.core.config import get_config
from app.domain.models.file_models import (
    DomainFileMetadataModel,
    DomainFileSaveModel,
    DomainMetadataModel,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AWSS3StorageImpl:
    """S3 implementation of file storage."""

    def __init__(self):
        """Initialize the S3 client."""
        config = get_config()
        if config.environment == "local":
            self.s3_client = boto3.client(
                's3',
                endpoint_url=config.aws.endpoint_url,
                aws_access_key_id=config.aws.access_key_id,
                aws_secret_access_key=config.aws.secret_access_key,
                region_name=config.aws.region
            )
        else:
            self.s3_client = boto3.client(
                's3',
                region_name=config.aws.region,
                aws_access_key_id=config.aws.access_key_id,
                aws_secret_access_key=config.aws.secret_access_key
            )
        self.bucket_pdf_files = config.aws.s3_bucket_pdf_files
        self.bucket_structured_data = config.aws.s3_bucket_structured_data
        self.region = config.aws.region

        # Ensure bucket exists
        self._ensure_bucket_exists(self.bucket_pdf_files)
        self._ensure_bucket_exists(self.bucket_structured_data)

    def _ensure_bucket_exists(self, bucket_name: str):
        """
        Ensure that an S3 bucket exists, creating it if necessary.
        Only creates the bucket if it truly doesn't exist (404 error).

        Args:
            bucket_name: Name of the bucket to ensure exists
        """
        try:
            self.s3_client.head_bucket(Bucket=bucket_name)
            logger.info(f"Bucket {bucket_name} already exists")
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', '')
            # Only create bucket if it doesn't exist (404)
            if error_code == '404' or error_code == 'NoSuchBucket':
                logger.warning(f"Bucket {bucket_name} does not exist. Creating bucket...")
                try:
                    # For us-east-1, don't specify location constraint
                    # For other regions, specify the location constraint
                    if self.region == "us-east-1":
                        self.s3_client.create_bucket(Bucket=bucket_name)
                    else:
                        # For non-us-east-1 regions, always specify location constraint
                        # This is required for region-specific endpoints (including LocalStack)
                        self.s3_client.create_bucket(
                            Bucket=bucket_name,
                            CreateBucketConfiguration={
                                "LocationConstraint": self.region
                            }
                        )
                    logger.info(f"Successfully created bucket {bucket_name}")
                except ClientError as create_error:
                    error_code = create_error.response.get('Error', {}).get('Code', '')
                    # If bucket already exists (race condition), that's okay
                    if error_code == 'BucketAlreadyExists' or error_code == 'BucketAlreadyOwnedByYou':
                        logger.info(f"Bucket {bucket_name} was created by another process")
                    else:
                        logger.error(f"Failed to create bucket {bucket_name}: {str(create_error)}")
                        raise
            else:
                # Other errors (403 Forbidden, etc.) - bucket might exist but we can't access it
                # Log warning but don't try to create (might be permission issue)
                logger.warning(f"Could not verify bucket {bucket_name} exists (error: {error_code}). Assuming it exists.")
        except Exception as e:
            # For any other unexpected errors, log and assume bucket exists
            logger.warning(f"Unexpected error checking bucket {bucket_name}: {str(e)}. Assuming it exists.")

    def update_metadata_json(
        self,
        job_id: str,
        job_name: str,
        building_ids: List[str],
        files: List[DomainFileMetadataModel],
    ) -> str:
        """
        Update metadata.json to S3 using new bucket structure.
        """
        metadata = DomainMetadataModel(
            project_id=job_id,
            project_name=job_name,
            building_id=building_ids,
            files=files
        )
        self.s3_client.put_object(
            Bucket=self.bucket_pdf_files,
            Key=f"{job_id}/metadata.json",
            Body=json.dumps(metadata.dict(), ensure_ascii=False),
            ContentType='application/json'
        )

    def upload_metadata_json(
        self,
        job_id: str,
        job_name: str,
        building_ids: List[str],
        files: List[DomainFileMetadataModel],
        existing_metadata: Optional[DomainMetadataModel] = None,
    ) -> str:
        """
        Upload metadata.json to S3 using new bucket structure.

        Args:
            job_id: Unique identifier for the job
            job_name: Name of the job
            building_ids: List of building IDs associated with the job
            files: List of file metadata dictionaries
            existing_metadata: Optional existing metadata to merge with

        Returns:
            str: S3 path where the metadata file was stored
        """
        old_metadata = self.get_metadata_json(job_id)
        # Create metadata object that reflects current database state
        files.extend(old_metadata.files if old_metadata else [])
        metadata = DomainMetadataModel(
            project_id=job_id,
            project_name=job_name,
            building_id=building_ids,
            files=files # Use the files passed in (should be current DB state)
        )

        # Updated S3 path structure: {job_id}/metadata.json
        metadata_key = f"{job_id}/metadata.json"

        # Convert to JSON
        metadata_json = json.dumps(metadata.dict(), ensure_ascii=False)

        # Log metadata.json content for debugging/demonstration
        print("=" * 80)
        print(f"🔄 WRITING metadata.json to S3 bucket: {self.bucket_pdf_files}")
        print(f"📁 S3 Key: {metadata_key}")
        print("📄 Metadata.json content:")
        print(json.dumps(metadata.dict(), ensure_ascii=False, indent=2))
        print("=" * 80)

        logger.warning("=" * 80)
        logger.warning(f"🔄 WRITING metadata.json to S3 bucket: {self.bucket_pdf_files}")
        logger.warning(f"📁 S3 Key: {metadata_key}")
        logger.warning("📄 Metadata.json content:")
        logger.warning(json.dumps(metadata.dict(), ensure_ascii=False, indent=2))
        logger.warning("=" * 80)

        try:
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_pdf_files,
                Key=metadata_key,
                Body=metadata_json.encode('utf-8'),
                ContentType='application/json'
            )

            print(f"✅ SUCCESS: metadata.json successfully written to S3: {metadata_key}")
            logger.warning(f"✅ SUCCESS: metadata.json successfully written to S3: {metadata_key}")
            return metadata_key
        except Exception as e:
            raise Exception(f"Failed to upload metadata JSON: {str(e)}")

    def get_metadata_json(self, job_id: str) -> Optional[DomainMetadataModel]:
        """
        Retrieve metadata JSON from S3 using new bucket structure.

        Args:
            job_id: Job ID to retrieve metadata for

        Returns:
            DomainMetadataModel: The retrieved metadata or None if not found
        """
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_pdf_files,
                Key=f"{job_id}/metadata.json"
            )

            metadata_json = response['Body'].read().decode('utf-8')
            json_data = json.loads(metadata_json)

            # Log the JSON structure for debugging
            logger.info(f"Retrieved metadata JSON for job {job_id}: {json.dumps(json_data, indent=2)}")

            # Handle potential field name mismatches for batch compatibility
            # Map job_id/job_name to project_id/project_name for batch system compatibility
            if 'job_id' in json_data and 'project_id' not in json_data:
                json_data['project_id'] = json_data.pop('job_id')
            if 'job_name' in json_data and 'project_name' not in json_data:
                json_data['project_name'] = json_data.pop('job_name')

            # Handle building_ids vs building_id mismatch
            if 'building_ids' in json_data and 'building_id' not in json_data:
                json_data['building_id'] = json_data.pop('building_ids')

            # Handle potential file metadata field mismatches
            if 'files' in json_data and isinstance(json_data['files'], list):
                for file_data in json_data['files']:
                    if isinstance(file_data, dict):
                        # Handle file_path vs path mismatch
                        if 'file_path' in file_data and 'path' not in file_data:
                            file_data['path'] = file_data.pop('file_path')
                        # Handle file_name vs name mismatch
                        if 'file_name' in file_data and 'name' not in file_data:
                            file_data['name'] = file_data.pop('file_name')

            return DomainMetadataModel(**json_data)
        except self.s3_client.exceptions.NoSuchKey:
            # This is expected for new jobs that don't have metadata.json yet
            logger.info(f"No existing metadata.json found for job {job_id} - this is normal for new jobs")
            return None
        except Exception as e:
            # Check if it's a NoSuchKey error with different exception type
            if 'NoSuchKey' in str(e):
                logger.info(f"No existing metadata.json found for job {job_id} - this is normal for new jobs (NoSuchKey)")
                return None

            # Log actual errors (not NoSuchKey) as errors
            logger.error(f"Failed to retrieve metadata JSON for job {job_id}: {str(e)}")
            logger.error(f"JSON content that failed validation: {metadata_json if 'metadata_json' in locals() else 'N/A'}")

            # If it's a Pydantic validation error, log more details
            if hasattr(e, 'errors'):
                logger.error(f"Pydantic validation errors: {e.errors()}")

            return None

    async def upload_files(self, job_id: str, files: List[UploadFile], type: str = "drawing") -> List[DomainFileSaveModel]:
        """
        Upload multiple files to S3 using new bucket structure.

        Args:
            job_id: Job ID to upload files for
            files: List of UploadFile objects
            type: Type of the files being uploaded, defaults to "drawing"
        """
        uploaded_files: List[DomainFileSaveModel] = []
        logger.info(f"📤 Starting upload of {len(files)} files to S3 for job {job_id}")

        for file in files:
            await file.seek(0)

            id = str(uuid.uuid4())

            # Updated S3 path structure: {job_id}/files/{file_id}.pdf
            s3_path = f"{job_id}/files/{id}.pdf"

            logger.info(f"  ⬆️  Uploading: {file.filename} → {s3_path}")

            try:
                # Upload to S3
                self.s3_client.upload_fileobj(
                    file.file,
                    self.bucket_pdf_files,
                    s3_path,
                    ExtraArgs={"ContentType": file.content_type},
                )

                logger.info(f"  ✅ Uploaded successfully: {file.filename} (ID: {id})")

                uploaded_files.append(DomainFileSaveModel(
                    id=id,
                    file_name=file.filename,
                    file_path=f"files/{id}.pdf",
                    content_type=file.content_type,
                    type=type,
                    building_id=None,  # Building ID will be set by the service layer
                ))

            except Exception as e:
                logger.error(f"  ❌ Error uploading file {file.filename}: {str(e)}")

        logger.info(f"✅ Successfully uploaded {len(uploaded_files)}/{len(files)} files to S3")
        return uploaded_files

    async def download_file(self, file_path: str) -> BytesIO:
        """
        Download a file from S3.

        Args:
            file_path: The path to the file in S3

        Returns:
            BytesIO: The file content as a BytesIO object
        """
        try:
            file_stream = BytesIO()
            self.s3_client.download_fileobj(
                self.bucket_pdf_files,
                file_path,
                file_stream
            )
            file_stream.seek(0)

            return file_stream
        except Exception as e:
            logger.error(f"Error downloading file: {str(e)}")
            raise Exception(f"Failed to download file: {str(e)}")

    async def download_image(self, file_path: str) -> BytesIO:
        """
        Download an image file from S3 structured data bucket.

        This method is specifically for downloading extracted images like thumbnails
        that are stored in the structured data bucket.

        Args:
            file_path: The path to the image file in S3

        Returns:
            BytesIO: The image file content as a BytesIO object
        """
        try:
            file_stream = BytesIO()
            logger.info(f"Downloading image from structured data bucket: {file_path}")

            self.s3_client.download_fileobj(
                self.bucket_structured_data,
                file_path,
                file_stream
            )
            file_stream.seek(0)

            return file_stream
        except Exception as e:
            logger.error(f"Error downloading image from structured data bucket: {str(e)}")
            raise Exception(f"Failed to download image: {str(e)}")

    async def download_files(self, file_paths: List[str]) -> List[BytesIO]:
        """
        Download multiple files from S3.

        Args:
            file_paths: List of paths to the files in S3

        Returns:
            List[BytesIO]: List of file contents as BytesIO objects
        """
        downloaded_files = []

        for file_path in file_paths:
            try:
                file_stream = BytesIO()
                self.s3_client.download_fileobj(
                    self.bucket_pdf_files,
                    file_path,
                    file_stream
                )
                file_stream.seek(0)

                downloaded_files.append(file_stream)
            except Exception as e:
                logger.error(f"Error downloading file {file_path}: {str(e)}")

        return downloaded_files

    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from S3.

        Args:
            file_path: The path to the file in S3

        Returns:
            bool: True if the file was deleted, False otherwise
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_pdf_files,
                Key=file_path
            )

            return True
        except Exception as e:
            raise Exception(f"Failed to delete file: {str(e)}")

    def list_files(self, prefix: str = '') -> list:
        """
        List files in S3.

        Args:
            prefix: The prefix to filter files

        Returns:
            list: A list of file paths
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_pdf_files,
                Prefix=prefix
            )

            return [obj['Key'] for obj in response.get('Contents', [])]
        except Exception as e:
            raise Exception(f"Failed to list files: {str(e)}")

    def get_file_metadata(self, file_path: str) -> dict:
        """
        Get metadata for a file in S3.

        Args:
            file_path: The path to the file in S3

        Returns:
            dict: The metadata for the file
        """
        try:
            response = self.s3_client.head_object(
                Bucket=self.bucket_pdf_files,
                Key=file_path
            )

            return {
                'size': response['ContentLength'],
                'last_modified': response['LastModified'],
                'content_type': response.get('ContentType'),
                'etag': response.get('ETag')
            }
        except Exception as e:
            raise Exception(f"Failed to get file metadata: {str(e)}")

    def get_file_url(self, file_path: str, expires_in: int = 3600) -> str:
        """
        Get a pre-signed URL for a file in S3.

        Args:
            file_path: The path to the file in S3
            expires_in: Expiration time in seconds

        Returns:
            str: The pre-signed URL for the file
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_pdf_files,
                    'Key': file_path
                },
                ExpiresIn=expires_in
            )

            return url
        except Exception as e:
            raise Exception(f"Failed to generate presigned URL: {str(e)}")

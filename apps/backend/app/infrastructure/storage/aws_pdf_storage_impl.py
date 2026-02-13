from io import BytesIO

import boto3
from botocore.exceptions import ClientError
from pydantic_core import ValidationError

from app.core.config import Settings  # Import the main Settings class


class AWSS3PDFStorageImpl:
    """Implementation of PDF storage using AWS S3"""

    # Default job folder and allowed categories
    BASE_FOLDER = "Projects"
    ALLOWED_CATEGORIES = ["Drawing", "Drawing", "Figures", "Equipment", "Room", "Floor"]

    def __init__(self, region_name: str | None = None):
        """
        Initialize AWS S3 client
        Loads configuration using the central Settings class.

        Args:
            region_name (str | None): Region name. If None, automatically resolved from environment variables

        Raises:
            ValueError: If AWS settings cannot be loaded from the Settings class.
        """
        try:
            settings = Settings()
            self.bucket_pdf_files = settings.aws_s3_bucket_pdf_files
            self.aws_access_key_id = settings.aws_access_key_id
            self.aws_secret_access_key = settings.aws_secret_access_key

            if (
                not self.bucket_pdf_files
                or not self.aws_access_key_id
                or not self.aws_secret_access_key
            ):
                raise ValueError(
                    "AWS S3 bucket name, access key, or secret key missing in settings."
                )

        except ValidationError as e:
            print("Error loading Settings for AWS S3 configuration:", e)
            raise ValueError("Failed to load required settings for AWS S3.") from e
        except Exception as e:
            print(f"An unexpected error occurred during settings load: {e}")
            raise ValueError("Unexpected error initializing AWS S3 settings.") from e

        # Initialize S3 client
        self.s3_client = boto3.client(
            "s3",
            region_name=region_name,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key,
        )

    def get_pdf_stream(self, file_path: str) -> BytesIO:
        """
        Get PDF from S3 as memory stream

        Args:
            file_path (str): Object key in S3

        Returns:
            BytesIO: PDF memory stream
        """
        response = self.s3_client.get_object(Bucket=self.bucket_pdf_files, Key=file_path)
        return BytesIO(response["Body"].read())

    def get_pdf_bytes(self, file_path: str) -> bytes:
        """
        Get PDF from S3 as bytes

        Args:
            file_path (str): Object key in S3

        Returns:
            bytes: PDF byte data
        """
        response = self.s3_client.get_object(Bucket=self.bucket_pdf_files, Key=file_path)
        return response["Body"].read()

    def list_blobs(self, prefix: str = "") -> list[str]:
        """
        Get list of PDF objects in S3

        Args:
            prefix (str): Search prefix

        Returns:
            list[str]: List of object keys
        """
        response = self.s3_client.list_objects_v2(
            Bucket=self.bucket_pdf_files, Prefix=prefix
        )

        if "Contents" not in response:
            return []

        return [obj["Key"] for obj in response["Contents"]]

    def upload_pdf(self, file_path: str, pdf_bytes: bytes) -> None:
        """
        Upload PDF to AWS S3

        Args:
            file_path (str): S3 object key to upload
            pdf_bytes (bytes): PDF byte data to upload
        """
        self.s3_client.put_object(
            Bucket=self.bucket_pdf_files,
            Key=file_path,
            Body=pdf_bytes,
            ContentType="application/pdf",
        )

    def exists(self, file_path: str) -> bool:
        """
        Check if specified object exists in S3

        Args:
            file_path (str): S3 object key to check

        Returns:
            bool: True if exists, False otherwise
        """
        try:
            self.s3_client.head_object(Bucket=self.bucket_pdf_files, Key=file_path)
            return True
        except ClientError as e:
            # 404 error means object does not exist
            if e.response["Error"]["Code"] == "404":
                return False
            # Raise exception for other errors
            raise

    def create_presigned_url(self, file_path: str, expiration: int = 3600) -> str:
        """
        Generate signed URL for S3 object (for download)

        Args:
            file_path (str): S3 object key
            expiration (int): URL expiration time (seconds)

        Returns:
            str: Signed URL
        """
        try:
            url = self.s3_client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket_pdf_files, "Key": file_path},
                ExpiresIn=expiration,
            )
            return url
        except ClientError as e:
            print(f"Error generating presigned URL: {e}")
            raise

    def create_presigned_upload_url(
        self,
        file_path: str,
        expiration: int = 3600,
        content_type: str = "application/pdf",
    ) -> str:
        """
        Generate signed URL for S3 object upload

        Args:
            file_path (str): S3 object key
            expiration (int): URL expiration time (seconds)
            content_type (str): Content type of file to upload

        Returns:
            str: Signed upload URL
        """
        try:
            url = self.s3_client.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": self.bucket_pdf_files,
                    "Key": file_path,
                    "ContentType": content_type,
                },
                ExpiresIn=expiration,
            )
            return url
        except ClientError as e:
            print(f"Error generating presigned upload URL: {e}")
            raise

    def get_presigned_url_for_category(
        self, file_name: str, category: str, expiration: int = 3600
    ) -> str:
        """
        Generate signed URL for PDF upload using category

        Args:
            file_name (str): File name to upload
            category (str): File category (Drawing, Drawing, Figures, Equipment, Room, Floor)
            expiration (int): URL expiration time (seconds)

        Returns:
            str: Signed upload URL

        Raises:
            ValueError: If category is not allowed
        """
        if category not in self.ALLOWED_CATEGORIES:
            raise ValueError(
                f"Invalid category: {category}. Allowed categories: {self.ALLOWED_CATEGORIES}"
            )

        object_key = f"{self.BASE_FOLDER}/{category}/{file_name}"
        return self.create_presigned_upload_url(object_key, expiration)

    def list_files_by_category(self, category: str) -> list[str]:
        """
        Get list of files in specific category

        Args:
            category (str): File category

        Returns:
            list[str]: List of file keys

        Raises:
            ValueError: If category is not allowed
        """
        if category not in self.ALLOWED_CATEGORIES:
            raise ValueError(
                f"Invalid category: {category}. Allowed categories: {self.ALLOWED_CATEGORIES}"
            )

        prefix = f"{self.BASE_FOLDER}/{category}/"
        return self.list_blobs(prefix)

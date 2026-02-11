import boto3
from botocore.exceptions import ClientError


class S3PresignedService:
    def __init__(self, bucket_name: str, base_folder: str = "Projects"):
        self.bucket_name = bucket_name
        self.base_folder = base_folder
        self.s3_client = boto3.client("s3")

    def generate_presigned_url(
        self, category: str, file_name: str, expiration: int = 3600
    ) -> str:
        object_key = f"{self.base_folder}/{category}/{file_name}"

        try:
            url = self.s3_client.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": object_key,
                    "ContentType": "application/pdf",
                },
                ExpiresIn=expiration,
            )
            return url
        except ClientError as e:
            raise RuntimeError(f"Failed to generate pre-signed URL: {e}")

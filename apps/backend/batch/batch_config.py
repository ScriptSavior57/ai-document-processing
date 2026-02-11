import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

# Define possible .env file paths to try
ENV_FILES = [
    '.env.batch.local',  # local development
    '.env.batch.dev',    # development server
    '.env.batch',        # generic fallback
    '.env',              # final fallback
]

# Try to load environment variables from .env.batch.local or fallbacks
for env_file in ENV_FILES:
    env_path = Path(__file__).resolve().parent.parent / env_file
    if env_path.exists():
        print(f"Loading environment from: {env_path}")
        load_dotenv(dotenv_path=env_path)
        break
else:
    print("Warning: No environment file found. Using system environment variables.")


class BatchConfig(BaseModel):
    """Simplified configuration for batch jobs"""

    # Environment configuration
    environment: str = os.getenv("ENVIRONMENT", "development").strip()

    # Database configuration
    mysql_host: str = os.getenv("MYSQL_HOST", "localhost").strip()
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306").strip())
    mysql_database: str = os.getenv("MYSQL_DATABASE", "app_database").strip()
    mysql_user: str = os.getenv("MYSQL_USER", "user").strip()
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "password").strip()

    # AWS configuration
    aws_access_key_id: str = os.getenv("AWS_ACCESS_KEY_ID", "").strip()
    aws_secret_access_key: str = os.getenv("AWS_SECRET_ACCESS_KEY", "").strip()
    aws_s3_bucket_pdf_files: str = os.getenv("AWS_S3_BUCKET_PDF_FILES", "my-bucket").strip()
    aws_s3_bucket_structured_data: str = os.getenv("AWS_S3_BUCKET_STRUCTURED_DATA", "my-bucket").strip()
    aws_endpoint_url: str = os.getenv("AWS_ENDPOINT_URL", "").strip()
    aws_region: str = os.getenv("AWS_REGION", "us-east-1").strip()

    @property
    def db_url(self) -> str:
        """Construct database URL from components"""
        return f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"

    @property
    def s3_client_config(self) -> dict:
        """Return S3 client configuration"""
        return {
            "endpoint_url": self.aws_endpoint_url,
            "aws_access_key_id": self.aws_access_key_id,
            "aws_secret_access_key": self.aws_secret_access_key,
            "region_name": self.aws_region
        }


# Singleton config instance
config = BatchConfig()

# CI trigger: Testing direct import approach for batch tests

from enum import Enum
from functools import lru_cache

from pydantic import BaseModel
from pydantic_settings import BaseSettings


class Environment(str, Enum):
    LOCAL = "local"
    DEVELOPMENT = "development"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """
    Application configuration from environment variables

    Database settings:
        MYSQL_DATABASE: MySQL database name
        MYSQL_USER: MySQL user
        MYSQL_PASSWORD: MySQL password
        MYSQL_HOST: MySQL host
        MYSQL_PORT: MySQL port

    AWS S3 settings:
        AWS_ACCESS_KEY_ID: AWS access key ID
        AWS_SECRET_ACCESS_KEY: AWS secret access key
        AWS_S3_BUCKET_PDF_FILES: S3 bucket name for pdf files
        AWS_S3_BUCKET_STRUCTURED_DATA: S3 bucket name for structured data
        AWS_REGION: AWS region
        AWS_ENDPOINT_URL: AWS endpoint URL for LocalStack
        AWS_STEP_FUNCTION_ARN: AWS Step Function state machine ARN (optional)
        AWS_BATCH5_JOB_QUEUE: AWS Batch job queue for batch 5
        AWS_BATCH5_JOB_DEFINITION: AWS Batch job definition for batch 5

    Authentication settings:
        SECRET_KEY: Secret key for JWT encoding
        ALGORITHM: Algorithm for JWT encoding
        ACCESS_TOKEN_EXPIRE_MINUTES: Token expiration time in minutes
    """

    # Environment
    environment: str = "development"

    # Database configuration
    mysql_database: str
    mysql_user: str
    mysql_password: str
    mysql_host: str
    mysql_port: str

    # AWS S3 configuration
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str
    aws_s3_bucket_pdf_files: str
    aws_s3_bucket_structured_data: str
    aws_endpoint_url: str = ""  # Optional endpoint URL for LocalStack
    aws_step_function_arn: str = ""  # Optional step function ARN
    aws_batch5_job_queue: str = ""  # Optional batch job queue for batch 5
    aws_batch5_job_definition: str = ""  # Optional batch job definition for batch 5

    # Authentication
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: str = "30"

    class Config:
        # No env_file specified - we're loading manually above
        # to support environment-specific files
        env_file = None
        extra = "allow"

        # Environment variable mappings
        fields = {
            "environment": {"env": "ENVIRONMENT"},
            "mysql_database": {"env": "MYSQL_DATABASE"},
            "mysql_user": {"env": "MYSQL_USER"},
            "mysql_password": {"env": "MYSQL_PASSWORD"},
            "mysql_host": {"env": "MYSQL_HOST"},
            "mysql_port": {"env": "MYSQL_PORT"},
            "aws_access_key_id": {"env": "AWS_ACCESS_KEY_ID"},
            "aws_secret_access_key": {"env": "AWS_SECRET_ACCESS_KEY"},
            "aws_s3_bucket_pdf_files": {"env": "AWS_S3_BUCKET_PDF_FILES"},
            "aws_s3_bucket_structured_data": {"env": "AWS_S3_BUCKET_STRUCTURED_DATA"},
            "aws_region": {"env": "AWS_REGION"},
            "aws_endpoint_url": {"env": "AWS_ENDPOINT_URL"},
            "aws_step_function_arn": {"env": "AWS_STEP_FUNCTION_ARN"},
            "aws_batch5_job_queue": {"env": "AWS_BATCH5_JOB_QUEUE"},
            "aws_batch5_job_definition": {"env": "AWS_BATCH5_JOB_DEFINITION"},
            "secret_key": {"env": "SECRET_KEY"},
            "algorithm": {"env": "ALGORITHM"},
            "access_token_expire_minutes": {"env": "ACCESS_TOKEN_EXPIRE_MINUTES"},
        }

    @property
    def constructed_db_url(self) -> str:
        """
        Constructs database URL from components if not provided directly
        """
        return f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"


class DatabaseConfig(BaseModel):
    url: str


class AWSConfig(BaseModel):
    """AWS S3 configuration"""
    endpoint_url: str
    access_key_id: str
    secret_access_key: str
    s3_bucket_pdf_files: str
    s3_bucket_structured_data: str
    region: str
    step_function_arn: str = ""  # Optional step function ARN
    batch5_job_queue: str = ""  # Optional batch job queue for batch 5
    batch5_job_definition: str = ""  # Optional batch job definition for batch 5


class AuthConfig(BaseModel):
    """Authentication configuration"""
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int


# Added for backward compatibility
# class DocumentIntelligence(BaseModel):
#     """Document Intelligence configuration (placeholder)"""
#     endpoint: str = ""
#     key: str = ""


class AppConfig(BaseModel):
    """Application configuration class"""
    environment: Environment
    database: DatabaseConfig
    aws: AWSConfig
    auth: AuthConfig
    # documentIngelligence: DocumentIntelligence = DocumentIntelligence()

    @classmethod
    def load(cls) -> "AppConfig":
        """Load configuration and create AppConfig instance"""
        settings = Settings()
        return cls(
            environment=Environment(settings.environment),
            database=DatabaseConfig(
                url=settings.constructed_db_url,
            ),
            aws=AWSConfig(
                endpoint_url=settings.aws_endpoint_url,
                access_key_id=settings.aws_access_key_id,
                secret_access_key=settings.aws_secret_access_key,
                s3_bucket_pdf_files=settings.aws_s3_bucket_pdf_files,
                s3_bucket_structured_data=settings.aws_s3_bucket_structured_data,
                region=settings.aws_region,
                step_function_arn=settings.aws_step_function_arn,
                batch5_job_queue=settings.aws_batch5_job_queue,
                batch5_job_definition=settings.aws_batch5_job_definition,
            ),
            auth=AuthConfig(
                secret_key=settings.secret_key,
                algorithm=settings.algorithm,
                access_token_expire_minutes=int(settings.access_token_expire_minutes),
            ),
            # documentIngelligence=DocumentIntelligence()
        )


@lru_cache
def get_config() -> AppConfig:
    """
    Returns cached AppConfig instance
    """
    return AppConfig.load()


# app/config.py

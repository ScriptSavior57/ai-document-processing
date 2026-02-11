from io import BytesIO

import boto3
from botocore.exceptions import ClientError
from pydantic_core import ValidationError

from app.core.config import Settings  # Import the main Settings class


class AWSS3PDFStorageImpl:
    """AWS S3によるPDFストレージの実装"""

    # Default job folder and allowed categories
    BASE_FOLDER = "Projects"
    ALLOWED_CATEGORIES = ["Drawing", "Drawing", "Figures", "Equipment", "Room", "Floor"]

    def __init__(self, region_name: str | None = None):
        """
        AWS S3クライアントの初期化
        Loads configuration using the central Settings class.

        Args:
            region_name (str | None): リージョン名。Noneの場合、環境変数等から自動解決される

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

        # S3クライアントの初期化
        self.s3_client = boto3.client(
            "s3",
            region_name=region_name,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key,
        )

    def get_pdf_stream(self, file_path: str) -> BytesIO:
        """
        S3からPDFをメモリストリームとして取得

        Args:
            file_path (str): S3内のオブジェクトキー

        Returns:
            BytesIO: PDFのメモリストリーム
        """
        response = self.s3_client.get_object(Bucket=self.bucket_pdf_files, Key=file_path)
        return BytesIO(response["Body"].read())

    def get_pdf_bytes(self, file_path: str) -> bytes:
        """
        S3からPDFをbytes形式で取得

        Args:
            file_path (str): S3内のオブジェクトキー

        Returns:
            bytes: PDFのバイトデータ
        """
        response = self.s3_client.get_object(Bucket=self.bucket_pdf_files, Key=file_path)
        return response["Body"].read()

    def list_blobs(self, prefix: str = "") -> list[str]:
        """
        S3内のPDFオブジェクト一覧を取得

        Args:
            prefix (str): 検索プレフィックス

        Returns:
            list[str]: オブジェクトキーのリスト
        """
        response = self.s3_client.list_objects_v2(
            Bucket=self.bucket_pdf_files, Prefix=prefix
        )

        if "Contents" not in response:
            return []

        return [obj["Key"] for obj in response["Contents"]]

    def upload_pdf(self, file_path: str, pdf_bytes: bytes) -> None:
        """
        PDFをAWS S3にアップロード

        Args:
            file_path (str): アップロードするS3オブジェクトキー
            pdf_bytes (bytes): アップロードするPDFのバイトデータ
        """
        self.s3_client.put_object(
            Bucket=self.bucket_pdf_files,
            Key=file_path,
            Body=pdf_bytes,
            ContentType="application/pdf",
        )

    def exists(self, file_path: str) -> bool:
        """
        指定されたオブジェクトがS3に存在するかを確認

        Args:
            file_path (str): 確認するS3オブジェクトキー

        Returns:
            bool: 存在する場合はTrue、それ以外はFalse
        """
        try:
            self.s3_client.head_object(Bucket=self.bucket_pdf_files, Key=file_path)
            return True
        except ClientError as e:
            # 404エラーの場合はオブジェクトが存在しない
            if e.response["Error"]["Code"] == "404":
                return False
            # その他のエラーの場合は例外を発生させる
            raise

    def create_presigned_url(self, file_path: str, expiration: int = 3600) -> str:
        """
        S3オブジェクトへの署名付きURLを生成（ダウンロード用）

        Args:
            file_path (str): S3オブジェクトキー
            expiration (int): URLの有効期限（秒）

        Returns:
            str: 署名付きURL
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
        S3オブジェクトアップロード用の署名付きURLを生成

        Args:
            file_path (str): S3オブジェクトキー
            expiration (int): URLの有効期限（秒）
            content_type (str): アップロードするファイルのコンテンツタイプ

        Returns:
            str: 署名付きアップロードURL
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
        カテゴリを使用してPDFアップロード用の署名付きURLを生成

        Args:
            file_name (str): アップロードするファイル名
            category (str): ファイルのカテゴリ（Drawing, Drawing, Figures, Equipment, Room, Floor）
            expiration (int): URLの有効期限（秒）

        Returns:
            str: 署名付きアップロードURL

        Raises:
            ValueError: カテゴリが許可されていない場合
        """
        if category not in self.ALLOWED_CATEGORIES:
            raise ValueError(
                f"Invalid category: {category}. Allowed categories: {self.ALLOWED_CATEGORIES}"
            )

        object_key = f"{self.BASE_FOLDER}/{category}/{file_name}"
        return self.create_presigned_upload_url(object_key, expiration)

    def list_files_by_category(self, category: str) -> list[str]:
        """
        特定のカテゴリ内のファイル一覧を取得

        Args:
            category (str): ファイルのカテゴリ

        Returns:
            list[str]: ファイルキーのリスト

        Raises:
            ValueError: カテゴリが許可されていない場合
        """
        if category not in self.ALLOWED_CATEGORIES:
            raise ValueError(
                f"Invalid category: {category}. Allowed categories: {self.ALLOWED_CATEGORIES}"
            )

        prefix = f"{self.BASE_FOLDER}/{category}/"
        return self.list_blobs(prefix)

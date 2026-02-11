from io import BytesIO

from azure.storage.blob import BlobServiceClient

from app.core.settings import get_config
from app.domain.interfaces.pdf.pdf_storage import IPDFStorage


class AzurePDFStorageImpl(IPDFStorage):
    """Azure Blob StorageによるPDFストレージの実装"""

    def __init__(
        self, connection_string: str | None = None, container_name: str | None = None
    ):
        """
        Azure Blob Storageクライアントの初期化

        Args:
            connection_string (str | None): 接続文字列。Noneの場合は環境変数から読み込み
            container_name (str | None): コンテナ名。Noneの場合は環境変数から読み込み
        """
        settings = get_config().storage
        self.client = BlobServiceClient.from_connection_string(
            connection_string or settings.connection_string
        )
        self.container = self.client.get_container_client(
            container_name or settings.container_name
        )

    def get_pdf_stream(self, blob_name: str) -> BytesIO:
        """
        Blobをメモリストリームとして取得

        Args:
            blob_name (str): Blob名

        Returns:
            BytesIO: PDFのメモリストリーム
        """
        blob_client = self.container.get_blob_client(blob_name)
        download_stream = blob_client.download_blob()
        return BytesIO(download_stream.readall())

    def get_pdf_bytes(self, blob_name: str) -> bytes:
        """
        Blobをbytes形式で取得

        Args:
            blob_name (str): Blob名

        Returns:
            bytes: PDFのバイトデータ
        """
        blob_client = self.container.get_blob_client(blob_name)
        return blob_client.download_blob().readall()

    def list_blobs(self, prefix: str = "") -> list[str]:
        """
        Blob一覧を取得

        Args:
            prefix (str): 検索プレフィックス

        Returns:
            list[str]: Blob名のリスト
        """
        return [
            blob.name for blob in self.container.list_blobs(name_starts_with=prefix)
        ]

    def upload_pdf(self, blob_name: str, pdf_bytes: bytes) -> None:
        """
        PDFをAzure Blob Storageにアップロード
        Args:
            blob_name (str): アップロードするBlobの名前
            pdf_bytes (bytes): アップロードするPDFのバイトデータ
        """
        blob_client = self.container.get_blob_client(blob_name)
        blob_client.upload_blob(pdf_bytes, overwrite=True)

    def exists(self, blob_name: str) -> bool:
        """
        指定されたBlobが存在するかを確認
        Args:
            blob_name (str): 確認するBlobの名前
        Returns:
            bool: 存在する場合はTrue、それ以外はFalse
        """
        blob_client = self.container.get_blob_client(blob_name)
        return blob_client.exists()

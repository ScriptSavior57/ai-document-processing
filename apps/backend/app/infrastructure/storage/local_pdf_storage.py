import os
from io import BytesIO

from app.domain.interfaces.pdf.pdf_storage import IPDFStorage


class LocalPDFStorage(IPDFStorage):
    """ローカルファイルシステムからPDFを取得するストレージ"""

    def __init__(self, base_path: str = ""):
        """
        初期化

        Args:
            base_path (str): PDFファイルの基準パス
        """
        self.base_path = base_path

    def get_pdf_bytes(self, file_path: str) -> bytes:
        """
        PDFファイルをバイト列として取得

        Args:
            file_path (str): PDFファイルのパス

        Returns:
            bytes: PDFファイルのバイト列
        """
        full_path = os.path.join(self.base_path, file_path)
        with open(full_path, "rb") as f:
            return f.read()

    def get_pdf_stream(self, file_path: str) -> BytesIO:
        """
        PDFファイルをストリームとして取得

        Args:
            file_path (str): PDFファイルのパス

        Returns:
            BytesIO: PDFファイルのストリーム
        """
        return BytesIO(self.get_pdf_bytes(file_path))

    def list_blobs(self, prefix: str = "") -> list[str]:
        """
        指定されたプレフィックスに一致するPDFファイルの一覧を取得

        Args:
            prefix (str): 検索プレフィックス

        Returns:
            list[str]: PDFファイルパスのリスト
        """
        base_dir = os.path.join(self.base_path, prefix)
        result = []
        if os.path.exists(base_dir):
            for root, _, files in os.walk(base_dir):
                for file in files:
                    if file.endswith(".pdf"):
                        rel_path = os.path.relpath(
                            os.path.join(root, file), self.base_path
                        )
                        result.append(rel_path)
        return result

import os
from io import BytesIO

from app.domain.interfaces.pdf.pdf_storage import IPDFStorage


class LocalPDFStorage(IPDFStorage):
    """Storage for retrieving PDFs from local file system"""

    def __init__(self, base_path: str = ""):
        """
        Initialize

        Args:
            base_path (str): Base path for PDF files
        """
        self.base_path = base_path

    def get_pdf_bytes(self, file_path: str) -> bytes:
        """
        Get PDF file as bytes

        Args:
            file_path (str): Path to PDF file

        Returns:
            bytes: PDF file bytes
        """
        full_path = os.path.join(self.base_path, file_path)
        with open(full_path, "rb") as f:
            return f.read()

    def get_pdf_stream(self, file_path: str) -> BytesIO:
        """
        Get PDF file as stream

        Args:
            file_path (str): Path to PDF file

        Returns:
            BytesIO: PDF file stream
        """
        return BytesIO(self.get_pdf_bytes(file_path))

    def list_blobs(self, prefix: str = "") -> list[str]:
        """
        Get list of PDF files matching the specified prefix

        Args:
            prefix (str): Search prefix

        Returns:
            list[str]: List of PDF file paths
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

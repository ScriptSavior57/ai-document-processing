"""Temporary implementation"""

from io import BytesIO
from typing import Dict

from app.domain.interfaces.file.file_storage_interface import IFileStorage


class InMemoryFileStorage(IFileStorage):
    def __init__(self):
        self._storage: Dict[str, BytesIO] = {}

    async def upload_file(
        self, file_path: str, file_data: BytesIO, content_type: str
    ) -> None:
        self._storage[file_path] = BytesIO(file_data.getvalue())

    async def download_file(self, file_path: str) -> BytesIO:
        if file_path not in self._storage:
            raise ValueError(f"File not found: {file_path}")

        return BytesIO(self._storage[file_path].getvalue())

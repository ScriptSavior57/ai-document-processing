from dataclasses import dataclass


@dataclass
class PDFFile:
    """PDFファイル値オブジェクト"""

    filename: str
    content: bytes

    def validate(self) -> bool:
        return self.content.startswith(b"%PDF")

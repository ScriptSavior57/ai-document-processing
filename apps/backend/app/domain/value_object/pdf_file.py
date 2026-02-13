from dataclasses import dataclass


@dataclass
class PDFFile:
    """PDF file value object"""

    filename: str
    content: bytes

    def validate(self) -> bool:
        return self.content.startswith(b"%PDF")

from dataclasses import dataclass


@dataclass
class ExcelFile:
    """Excel file value object"""

    filename: str
    content: bytes

    def validate(self) -> bool:
        return self.filename.endswith((".xlsx", ".xls"))

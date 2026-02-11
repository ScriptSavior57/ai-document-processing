from dataclasses import dataclass


@dataclass
class ExcelFile:
    """Excelファイル値オブジェクト"""

    filename: str
    content: bytes

    def validate(self) -> bool:
        return self.filename.endswith((".xlsx", ".xls"))

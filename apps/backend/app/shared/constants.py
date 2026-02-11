from enum import Enum


class DrawingTypeEn(str, Enum):
    """English Drawing Types"""
    DESIGN = "design"
    STRUCTURE = "structure"
    ELECTRICAL = "electrical"
    MECHANICAL = "mechanical"
    OTHER = "other"


class FigureTypeEn(str, Enum):
    """English Figure Types"""
    LEGEND = "legend"
    EQUIPMENT_LIST = "equipment_list"
    SPECIFICATION = "specification"
    SCHEDULE = "schedule"
    DETAIL = "detail"
    OTHER = "other"


# Translation mappings from Japanese to English
DRAWING_TYPE_JA_TO_EN = {
    "意匠図": DrawingTypeEn.DESIGN,
    "構造図": DrawingTypeEn.STRUCTURE,
    "電気設備図": DrawingTypeEn.ELECTRICAL,
    "機械設備図": DrawingTypeEn.MECHANICAL,
    "その他": DrawingTypeEn.OTHER,
    # Legacy mappings for backward compatibility
    "建築": DrawingTypeEn.DESIGN,
    "電気": DrawingTypeEn.ELECTRICAL,
    "機械": DrawingTypeEn.MECHANICAL,
    "設備": DrawingTypeEn.MECHANICAL,
    "構造": DrawingTypeEn.STRUCTURE,
}

FIGURE_TYPE_JA_TO_EN = {
    "凡例": FigureTypeEn.LEGEND,
    "設備リスト": FigureTypeEn.EQUIPMENT_LIST,
    "仕様": FigureTypeEn.SPECIFICATION,
    "スケジュール": FigureTypeEn.SCHEDULE,
    "詳細": FigureTypeEn.DETAIL,
    "その他": FigureTypeEn.OTHER,
}

# Translation mappings from English to Japanese (for display)
DRAWING_TYPE_EN_TO_JA = {
    DrawingTypeEn.DESIGN: "意匠図",
    DrawingTypeEn.STRUCTURE: "構造図",
    DrawingTypeEn.ELECTRICAL: "電気設備図",
    DrawingTypeEn.MECHANICAL: "機械設備図",
    DrawingTypeEn.OTHER: "その他",
}
FIGURE_TYPE_EN_TO_JA = {v: k for k, v in FIGURE_TYPE_JA_TO_EN.items()}

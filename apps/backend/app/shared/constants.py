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


# Translation mappings for backward compatibility (legacy support)
# These mappings handle old data that might have used different formats
DRAWING_TYPE_LEGACY_MAPPINGS = {
    "Design Drawing": DrawingTypeEn.DESIGN,
    "Structural Drawing": DrawingTypeEn.STRUCTURE,
    "Electrical Equipment Drawing": DrawingTypeEn.ELECTRICAL,
    "Mechanical Equipment Drawing": DrawingTypeEn.MECHANICAL,
    "Other": DrawingTypeEn.OTHER,
    # Legacy mappings for backward compatibility
    "Architecture": DrawingTypeEn.DESIGN,
    "Electrical": DrawingTypeEn.ELECTRICAL,
    "Mechanical": DrawingTypeEn.MECHANICAL,
    "Equipment": DrawingTypeEn.MECHANICAL,
    "Structure": DrawingTypeEn.STRUCTURE,
}

FIGURE_TYPE_LEGACY_MAPPINGS = {
    "Legend": FigureTypeEn.LEGEND,
    "Equipment List": FigureTypeEn.EQUIPMENT_LIST,
    "Specification": FigureTypeEn.SPECIFICATION,
    "Schedule": FigureTypeEn.SCHEDULE,
    "Detail": FigureTypeEn.DETAIL,
    "Other": FigureTypeEn.OTHER,
}

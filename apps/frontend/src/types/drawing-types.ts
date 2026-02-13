import { components } from "@/types/swagger/schema";

// Drawing types (new API) - now using actual drawing schema types
export type DrawingType = components["schemas"]["DrawingTypeEnum"];

export type DrawingResponseType =
  components["schemas"]["ApplicationDrawingResponseDto"];

export type DrawingWithContextResponseType =
  components["schemas"]["ApplicationDrawingWithContextResponseDto"];

export type DrawingCreateRequestType =
  components["schemas"]["ApplicationDrawingCreateRequestDto"];

export type DrawingUpdateRequestType =
  components["schemas"]["ApplicationDrawingUpdateRequestDto"];

export type DrawingPaginatedResponseType =
  components["schemas"]["ApplicationDrawingPaginatedResponseDto"];

// Legacy diagram types (for backward compatibility)
export type DiagramType = DrawingType;
export type DiagramResponseType = DrawingResponseType;
export type DiagramWithContextResponseType = DrawingWithContextResponseType;
export type DiagramCreateRequestType = DrawingCreateRequestType;
export type DiagramUpdateRequestType = DrawingUpdateRequestType;
export type DiagramPaginatedResponseType = DrawingPaginatedResponseType;

// Drawing pagination interfaces (new API)
export interface DrawingPaginationMeta {
  page: number;
  countPerPage: number;
  totalCount: number;
  totalPages: number;
}

export interface DrawingPaginatedResponse {
  items: DrawingResponseType[];
  meta: DrawingPaginationMeta;
}

// Legacy diagram pagination interfaces (for backward compatibility)
export interface DiagramPaginationMeta extends DrawingPaginationMeta {}
export interface DiagramPaginatedResponse {
  items: DrawingResponseType[];
  meta: DiagramPaginationMeta;
}

// Drawing Type Constants (new API)
export const DRAWING_TYPES = {
  DESIGN: "design",
  STRUCTURE: "structure",
  ELECTRICAL: "electrical",
  MECHANICAL: "mechanical",
  OTHER: "other",
} as const;

export type DrawingTypeEnum =
  (typeof DRAWING_TYPES)[keyof typeof DRAWING_TYPES];

// Legacy diagram type constants (for backward compatibility)
export const DIAGRAM_TYPES = DRAWING_TYPES;
export type DiagramTypeEnum = DrawingTypeEnum;

// Legacy constants for backward compatibility during transition
export const LEGACY_DIAGRAM_TYPES = {
  ARCHITECTURE: "DiagramTypeEn.ARCHITECTURE",
  ELECTRICAL: "DiagramTypeEn.ELECTRICAL",
  MECHANICAL: "DiagramTypeEn.MECHANICAL",
  PLUMBING: "DiagramTypeEn.PLUMBING",
  STRUCTURAL: "DiagramTypeEn.STRUCTURAL",
  OTHER: "DiagramTypeEn.OTHER",
} as const;

// Extracted Drawing Types with English labels (new API)
export enum ExtractedDrawingType {
  DRAWING_LIST = "Drawing List",
  PLAN = "Plan",
  ELEVATION = "Elevation",
  SECTION = "Section",
  DETAIL = "Detail",
  WIRING = "Wiring Diagram",
  LAYOUT = "Layout Diagram",
  SCHEDULE = "Schedule Diagram",
  DIAGRAM = "System Drawing",
  NOTE = "Specification Note",
  OTHER = "Other",
}

// Legacy extracted diagram types (for backward compatibility)
export enum ExtractedDiagramType {
  DIAGRAM_LIST = "Drawing List",
  PLAN = "Plan",
  ELEVATION = "Elevation",
  SECTION = "Section",
  DETAIL = "Detail",
  WIRING = "Wiring Diagram",
  LAYOUT = "Layout Diagram",
  SCHEDULE = "Schedule Diagram",
  DIAGRAM = "System Drawing",
  NOTE = "Specification Note",
  OTHER = "Other",
}

// Helper function to get language-appropriate label for extracted drawing type (new API)
export const getExtractedDrawingTypeLabel = (
  type: string | null | undefined,
  t: (key: string) => string,
): string => {
  if (!type) return "—";

  // Handle backend format that might contain both languages: "Plan | drawing"
  const parts = type.split(" | ");
  const japaneseLabel = parts[0]?.trim();
  const englishLabel = parts[1]?.trim();

  // If we have both parts, try to get translation first, then fallback to English
  if (parts.length === 2 && japaneseLabel && englishLabel) {
    // Try to find translation for the label
    const translationKey = getTranslationKey(japaneseLabel);

    if (translationKey) {
      const translated = t(`extractedTypes.${translationKey}`);

      if (translated !== `extractedTypes.${translationKey}`) {
        return translated;
      }
    }

    // Fallback to English label
    return englishLabel;
  }

  // Single value - try to get translation
  const singleValue = englishLabel || type;
  const translationKey = getTranslationKey(singleValue);

  if (translationKey) {
    const translated = t(`extractedTypes.${translationKey}`);

    if (translated !== `extractedTypes.${translationKey}`) {
      return translated;
    }
  }

  // Fallback to original value
  return singleValue || ExtractedDrawingType.OTHER;
};

// Legacy helper function (for backward compatibility)
export const getExtractedDiagramTypeLabel = getExtractedDrawingTypeLabel;

// Helper function to get translation key from English label or enum key
const getTranslationKey = (value: string): string | null => {
  // First check if it's an English label
  const englishKeyMap: Record<string, string> = {
    "Drawing List": "drawing_list",
    "Plan": "plan",
    "Elevation": "elevation",
    "Section": "section",
    "Detail": "detail",
    "Wiring Diagram": "wiring",
    "Layout Diagram": "layout",
    "Schedule Diagram": "schedule",
    "System Drawing": "diagram",
    "Specification Note": "note",
    "Other": "other",
  };

  if (englishKeyMap[value]) {
    return englishKeyMap[value];
  }

  // Then check if it's an enum key from backend
  const enumKeyMap: Record<string, string> = {
    DRAWING_LIST: "drawing_list",
    DIAGRAM_LIST: "drawing_list", // Legacy support
    PLAN: "plan",
    ELEVATION: "elevation",
    SECTION: "section",
    DETAIL: "detail",
    WIRING: "wiring",
    LAYOUT: "layout",
    SCHEDULE: "schedule",
    DIAGRAM: "diagram",
    NOTE: "note",
    OTHER: "other",
  };

  return enumKeyMap[value] || null;
};

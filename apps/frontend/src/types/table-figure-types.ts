import { components } from "@/types/swagger/schema";

// Table-Figure response type
export type TableFigureResponseType =
  components["schemas"]["ApplicationTableFigureResponseDto"];

export type TableFigureExpandedResponseType =
  components["schemas"]["ApplicationTableFigureExpandResponseDto"];

export type TableFigurePaginatedResponseType =
  components["schemas"]["ApplicationTableFigurePaginatedResponseDto"];

export type TableFigureCreateRequestType =
  components["schemas"]["ApplicationTableFigureCreateRequestDto"];

export type TableFigureUpdateRequestType =
  components["schemas"]["ApplicationTableFigureUpdateRequestDto"];

export type TableFigurePaginationMeta =
  components["schemas"]["ApplicationPaginationMetaDto"];

export type TableFigureTableItemType = {
  id: string;
  name: string;
  extractedType: string;
  createdAt: string;
  tableFigureData: TableFigureResponseType;
};

// New Extracted Table Types with English labels
export enum ExtractedTableType {
  DIAGRAM_LIST = "Drawing List",
  FINISH_SCHEDULE = "Finish Schedule",
  DOOR_WINDOW_SCHEDULE = "Door/Window Schedule",
  MATERIAL_TABLE = "Material Table",
  EQUIPMENT_LIST = "Equipment List",
  WIRING_TABLE = "Wiring Table",
  PIPING_TABLE = "Piping Table",
  MECHANICAL_EQUIPMENT = "Mechanical Equipment List",
  EQUIPMENT_LAYOUT = "Equipment Layout Table",
  LEGEND_TABLE = "Legend Table",
  SCHEDULE_TABLE = "Schedule Table",
  OTHER = "Other",
}

// Helper function to get language-appropriate label for extracted table type
export const getExtractedTableTypeLabel = (
  type: string | null | undefined,
  t: (key: string) => string,
): string => {
  if (!type) return "—";

  // Handle backend format that might contain both languages: "Finish Schedule | finish_schedule"
  const parts = type.split(" | ");
  const japaneseLabel = parts[0]?.trim();
  const englishLabel = parts[1]?.trim();

  // If we have both parts, try to get translation first, then fallback to English
  if (parts.length === 2 && japaneseLabel && englishLabel) {
    // Try to find translation for the label
    const translationKey = getTableTranslationKey(japaneseLabel);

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
  const translationKey = getTableTranslationKey(singleValue);

  if (translationKey) {
    const translated = t(`extractedTypes.${translationKey}`);

    if (translated !== `extractedTypes.${translationKey}`) {
      return translated;
    }
  }

  // Fallback to original value
  return singleValue || ExtractedTableType.OTHER;
};

// Helper function to get translation key from English table label or enum key
const getTableTranslationKey = (value: string): string | null => {
  // First check if it's an English label
  const englishKeyMap: Record<string, string> = {
    "Drawing List": "diagram_list",
    "Finish Schedule": "finish_schedule",
    "Door/Window Schedule": "door_window_schedule",
    "Material Table": "material_table",
    "Equipment List": "equipment_list",
    "Wiring Table": "wiring_table",
    "Piping Table": "piping_table",
    "Mechanical Equipment List": "mechanical_equipment",
    "Equipment Layout Table": "equipment_layout",
    "Legend Table": "legend_table",
    "Schedule Table": "schedule_table",
    "Other": "other",
  };

  if (englishKeyMap[value]) {
    return englishKeyMap[value];
  }

  // Then check if it's an enum key from backend
  const enumKeyMap: Record<string, string> = {
    DIAGRAM_LIST: "diagram_list",
    FINISH_SCHEDULE: "finish_schedule",
    DOOR_WINDOW_SCHEDULE: "door_window_schedule",
    MATERIAL_TABLE: "material_table",
    EQUIPMENT_LIST: "equipment_list",
    WIRING_TABLE: "wiring_table",
    PIPING_TABLE: "piping_table",
    MECHANICAL_EQUIPMENT: "mechanical_equipment",
    EQUIPMENT_LAYOUT: "equipment_layout",
    LEGEND_TABLE: "legend_table",
    SCHEDULE_TABLE: "schedule_table",
    OTHER: "other",
  };

  return enumKeyMap[value] || null;
};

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

// New Extracted Table Types with Japanese labels
export enum ExtractedTableType {
  DIAGRAM_LIST = "図面リスト",
  FINISH_SCHEDULE = "仕上表",
  DOOR_WINDOW_SCHEDULE = "建具表",
  MATERIAL_TABLE = "材料表",
  EQUIPMENT_LIST = "機器表",
  WIRING_TABLE = "配線表",
  PIPING_TABLE = "配管表",
  MECHANICAL_EQUIPMENT = "設備機器リスト",
  EQUIPMENT_LAYOUT = "設備機器配置表",
  LEGEND_TABLE = "略号一覧表",
  SCHEDULE_TABLE = "スケジュール表",
  OTHER = "その他",
}

// Helper function to get language-appropriate label for extracted table type
export const getExtractedTableTypeLabel = (
  type: string | null | undefined,
  t: (key: string) => string,
): string => {
  if (!type) return "—";

  // Handle backend format that might contain both languages: "仕上表 | finish_schedule"
  const parts = type.split(" | ");
  const japaneseLabel = parts[0]?.trim();
  const englishLabel = parts[1]?.trim();

  // If we have both parts, try to get translation first, then fallback to Japanese
  if (parts.length === 2 && japaneseLabel && englishLabel) {
    // Try to find translation for the Japanese label
    const translationKey = getTableTranslationKey(japaneseLabel);

    if (translationKey) {
      const translated = t(`extractedTypes.${translationKey}`);

      if (translated !== `extractedTypes.${translationKey}`) {
        return translated;
      }
    }

    // Fallback to Japanese label
    return japaneseLabel;
  }

  // Single value - try to get translation
  const singleValue = japaneseLabel || type;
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

// Helper function to get translation key from Japanese table label or enum key
const getTableTranslationKey = (value: string): string | null => {
  // First check if it's a Japanese label
  const japaneseKeyMap: Record<string, string> = {
    図面リスト: "diagram_list",
    仕上表: "finish_schedule",
    建具表: "door_window_schedule",
    材料表: "material_table",
    機器表: "equipment_list",
    配線表: "wiring_table",
    配管表: "piping_table",
    設備機器リスト: "mechanical_equipment",
    設備機器配置表: "equipment_layout",
    略号一覧表: "legend_table",
    スケジュール表: "schedule_table",
    その他: "other",
  };

  if (japaneseKeyMap[value]) {
    return japaneseKeyMap[value];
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

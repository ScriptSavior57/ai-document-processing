import { components } from "@/types/swagger/schema";

// Drawing-Figure Relations
export type DrawingFigureExpandResponseType =
  components["schemas"]["DrawingTableFigureExpandResponseDto"];
export type DrawingFigurePaginatedResponseType =
  components["schemas"]["ApplicationPaginationResponseDto_DrawingTableFigureExpandResponseDto_"];

// Drawing-Room Relations
export type DrawingRoomExpandResponseType =
  components["schemas"]["DrawingRoomExpandResponseDto"];
export type DrawingRoomPaginatedResponseType =
  components["schemas"]["ApplicationPaginationResponseDto_DrawingRoomExpandResponseDto_"];

// Drawing-Floor Relations
export type DrawingFloorExpandResponseType =
  components["schemas"]["DrawingFloorExpandResponseDto"];
export type DrawingFloorPaginatedResponseType =
  components["schemas"]["ApplicationPaginationResponseDto_DrawingFloorExpandResponseDto_"];

// Drawing-Equipment Relations (using generic types since schema types not available yet)
export type DrawingEquipmentExpandResponseType =
  components["schemas"]["DrawingEquipmentExpandResponseDto"];

export type DrawingEquipmentPaginatedResponseType =
  components["schemas"]["DrawingEquipmentPaginationResponseDto"];

// Legacy aliases for backward compatibility
export type DiagramEquipmentExpandResponseType =
  DrawingEquipmentExpandResponseType;
export type DiagramEquipmentPaginatedResponseType =
  DrawingEquipmentPaginatedResponseType;
export type DiagramFigureExpandResponseType = DrawingFigureExpandResponseType;
export type DiagramFigurePaginatedResponseType =
  DrawingFigurePaginatedResponseType;
export type DiagramRoomExpandResponseType = DrawingRoomExpandResponseType;
export type DiagramRoomPaginatedResponseType = DrawingRoomPaginatedResponseType;

// Equipment-Figure Relations (using generic types since schema types not available yet)
export type EquipmentTableFigureExpandResponseType =
  components["schemas"]["EquipmentTableFigureExpandResponseDto"];

export type EquipmentTableFigurePaginatedResponseType =
  components["schemas"]["ApplicationPaginationResponseDto_EquipmentTableFigureExpandResponseDto_"];

// Equipment-Room Relations (using generic types since schema types not available yet)
export interface EquipmentRoomExpandResponseType {
  id: string;
  equipmentId?: string;
  roomId?: string;
  equipment?: {
    id: string;
    name?: string;
  };
  room?: {
    id: string;
    name?: string;
  };
}

export type EquipmentRoomPaginatedResponseType =
  components["schemas"]["ApplicationPaginationResponseDto_ApplicationEquipmentRoomExpandResponseDto_"];

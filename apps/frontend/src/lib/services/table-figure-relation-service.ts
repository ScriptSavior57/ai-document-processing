import type { EquipmentTableFigurePaginatedResponseType } from "@/types/relation-types";
import type { components } from "@/types/swagger/schema";

import api from "./_api";

// Drawing types using the new schema
export type DrawingTableFigureExpandResponseType =
  components["schemas"]["DrawingTableFigureExpandResponseDto"];
export type DrawingTableFigureExpandPaginatedResponseType =
  components["schemas"]["ApplicationPaginationResponseDto_DrawingTableFigureExpandResponseDto_"];

interface GetFigureDrawingsParams {
  figureId?: string;
  drawingId?: string;
  page?: number;
  countPerPage?: number;
  expand?: boolean;
  fetchAll?: boolean;
}

interface GetFigureEquipmentsParams {
  figureId?: string;
  equipmentId?: string;
  page?: number;
  countPerPage?: number;
  expand?: boolean;
  fetchAll?: boolean;
}

class TableFigureRelationService {
  async getFigureDrawings(
    params: GetFigureDrawingsParams,
  ): Promise<EquipmentTableFigurePaginatedResponseType> {
    const response = await api.get<EquipmentTableFigurePaginatedResponseType>(
      "/drawing-table-figure",
      { params },
    );

    return response.data;
  }

  async getFigureEquipments(
    params: GetFigureEquipmentsParams,
  ): Promise<EquipmentTableFigurePaginatedResponseType> {
    const response = await api.get<EquipmentTableFigurePaginatedResponseType>(
      "/equipment-figure",
      { params },
    );

    return response.data;
  }
}

export const tableFigureRelationService = new TableFigureRelationService();

import api from "./_api";

import {
  DrawingEquipmentPaginatedResponseType,
  EquipmentTableFigurePaginatedResponseType,
  EquipmentRoomPaginatedResponseType,
} from "@/types/relation-types";

interface GetDrawingEquipmentsParams {
  equipmentId?: string;
  drawingId?: string;
  equipmentName?: string;
  page?: number;
  countPerPage?: number;
  expand?: boolean;
  fetchAll?: boolean;
}

interface GetEquipmentFiguresParams {
  equipmentId?: string;
  figureId?: string;
  page?: number;
  countPerPage?: number;
  expand?: boolean;
  fetchAll?: boolean;
}

interface GetEquipmentRoomsParams {
  equipmentId?: string;
  roomId?: string;
  page?: number;
  countPerPage?: number;
  expand?: boolean;
  fetchAll?: boolean;
}

class EquipmentRelationService {
  async getDrawingEquipments(
    params: GetDrawingEquipmentsParams,
  ): Promise<DrawingEquipmentPaginatedResponseType> {
    const response = await api.get<DrawingEquipmentPaginatedResponseType>(
      "/drawing-equipment",
      {
        params: {
          equipmentId: params?.equipmentId,
          drawingId: params?.drawingId,
          equipmentName: params?.equipmentName,
          page: params?.page || 1,
          countPerPage: params?.countPerPage || 10,
          expand: true,
          fetchAll: params?.fetchAll,
        },
      },
    );

    return response.data;
  }

  async getEquipmentFigures(
    params: GetEquipmentFiguresParams,
  ): Promise<EquipmentTableFigurePaginatedResponseType> {
    const response = await api.get<EquipmentTableFigurePaginatedResponseType>(
      "/equipment-figure",
      { params },
    );

    return response.data;
  }

  async getEquipmentRooms(
    params: GetEquipmentRoomsParams,
  ): Promise<EquipmentRoomPaginatedResponseType> {
    const response = await api.get<EquipmentRoomPaginatedResponseType>(
      "/equipment-room",
      { params },
    );

    return response.data;
  }
}

export const equipmentRelationService = new EquipmentRelationService();

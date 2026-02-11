import api from "./_api";

import { DrawingFloorPaginatedResponseType } from "@/types/relation-types";

// New drawing API
export const drawingFloorApi = {
  getDrawingFloor: async (params: {
    drawingId?: string;
    floorId?: string;
    page?: number;
    countPerPage?: number;
    expand?: boolean;
    fetchAll?: boolean;
  }): Promise<DrawingFloorPaginatedResponseType> => {
    const response = await api.get<DrawingFloorPaginatedResponseType>(
      "/drawing-floor",
      {
        params: {
          drawingId: params?.drawingId,
          floorId: params?.floorId,
          page: params?.page || 1,
          countPerPage: params?.countPerPage || 10,
          expand: true,
          fetchAll: params?.fetchAll,
        },
      },
    );

    return response.data;
  },
};

// Legacy API for backward compatibility
export const diagramFloorApi = {
  getDiagramFloor: async (params: {
    diagramId?: string; // Legacy parameter name for backward compatibility
    drawingId?: string; // New parameter name
    floorId?: string;
    page?: number;
    countPerPage?: number;
    expand?: boolean;
    fetchAll?: boolean;
  }): Promise<DrawingFloorPaginatedResponseType> => {
    // Use drawingId if provided, otherwise fall back to diagramId for backward compatibility
    const drawingId = params?.drawingId || params?.diagramId;

    return drawingFloorApi.getDrawingFloor({
      drawingId: drawingId,
      floorId: params?.floorId,
      page: params?.page,
      countPerPage: params?.countPerPage,
      expand: params?.expand,
      fetchAll: params?.fetchAll,
    });
  },
};

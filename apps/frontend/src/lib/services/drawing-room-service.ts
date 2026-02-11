import api from "./_api";

import { DrawingRoomPaginatedResponseType } from "@/types/relation-types";

// Types for drawing-room creation
interface DrawingRoomCreateRequest {
  drawingId: string;
  roomId: string;
  backgroundImageSize?: { width: number; height: number };
  backgroundImagePath?: string;
  pointsPt?: number[];
  bboxRelative?: {
    top_left: { x: number; y: number };
    bottom_right: { x: number; y: number };
  };
}

interface DrawingRoomCreateResponse {
  id: string;
  drawingId: string;
  roomId: string;
  createdAt: string;
  updatedAt: string;
}

// New drawing API
export const drawingRoomApi = {
  getDrawingRoom: async (params: {
    drawingId?: string;
    roomId?: string;
    roomName?: string;
    page?: number;
    countPerPage?: number;
    expand?: boolean;
    fetchAll?: boolean;
  }): Promise<DrawingRoomPaginatedResponseType> => {
    const response = await api.get<DrawingRoomPaginatedResponseType>(
      "/drawing-room",
      {
        params: {
          drawingId: params?.drawingId,
          roomId: params?.roomId,
          roomName: params?.roomName,
          page: params?.page || 1,
          countPerPage: params?.countPerPage || 10,
          expand: true,
          fetchAll: params?.fetchAll,
        },
      },
    );

    return response.data;
  },

  createDrawingRoom: async (
    request: DrawingRoomCreateRequest,
  ): Promise<DrawingRoomCreateResponse> => {
    const response = await api.post<DrawingRoomCreateResponse>(
      "/drawing-room",
      request,
    );

    return response.data;
  },
};

// Legacy API for backward compatibility
export const diagramRoomApi = {
  getDiagramRoom: async (params: {
    diagramId?: string; // Legacy parameter name for backward compatibility
    drawingId?: string; // New parameter name
    roomId?: string;
    page?: number;
    countPerPage?: number;
    expand?: boolean;
    fetchAll?: boolean;
  }): Promise<DrawingRoomPaginatedResponseType> => {
    // Use drawingId if provided, otherwise fall back to diagramId for backward compatibility
    const drawingId = params?.drawingId || params?.diagramId;

    return drawingRoomApi.getDrawingRoom({
      drawingId: drawingId,
      roomId: params?.roomId,
      page: params?.page,
      countPerPage: params?.countPerPage,
      expand: params?.expand,
      fetchAll: params?.fetchAll,
    });
  },
};

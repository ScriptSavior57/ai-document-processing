import api from "./_api";

import { DrawingFigurePaginatedResponseType } from "@/types/relation-types";

// New drawing API
export const drawingFigureApi = {
  getDrawingFigure: async (params: {
    drawingId?: string;
    figureId?: string;
    tableFigureName?: string;
    page?: number;
    countPerPage?: number;
    expand?: boolean;
    fetchAll?: boolean;
  }): Promise<DrawingFigurePaginatedResponseType> => {
    const response = await api.get<DrawingFigurePaginatedResponseType>(
      "/drawing-table-figure",
      {
        params: {
          drawingId: params?.drawingId,
          figureId: params?.figureId,
          tableFigureName: params?.tableFigureName,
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
export const diagramFigureApi = {
  getDiagramFigure: async (params: {
    diagramId?: string; // Legacy parameter name for backward compatibility
    drawingId?: string; // New parameter name
    figureId?: string;
    page?: number;
    countPerPage?: number;
    expand?: boolean;
    fetchAll?: boolean;
  }): Promise<DrawingFigurePaginatedResponseType> => {
    // Use drawingId if provided, otherwise fall back to diagramId for backward compatibility
    const drawingId = params?.drawingId || params?.diagramId;

    return drawingFigureApi.getDrawingFigure({
      drawingId: drawingId,
      figureId: params?.figureId,
      page: params?.page,
      countPerPage: params?.countPerPage,
      expand: params?.expand,
      fetchAll: params?.fetchAll,
    });
  },
};

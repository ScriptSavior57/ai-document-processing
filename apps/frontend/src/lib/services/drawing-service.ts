import api from "./_api";

import {
  DrawingCreateRequestType,
  DrawingPaginatedResponse,
  DrawingResponseType,
  DrawingUpdateRequestType,
  // Legacy imports for backward compatibility
  DiagramPaginatedResponse,
  DiagramUpdateRequestType,
} from "@/types/drawing-types";

interface GetDrawingsParams {
  jobId: string;
  page: number;
  countPerPage: number;
  search?: string; // For search term
  type?: string; // For drawing type filter
  buildingId?: string; // For building filter
}

class DrawingService {
  // New drawing methods
  async getDrawings(
    params: GetDrawingsParams,
  ): Promise<DrawingPaginatedResponse> {
    try {
      let url = `/drawings?page=${params.page}&countPerPage=${params.countPerPage}&deleted=false&expand=false`;

      if (params.jobId) {
        url += `&jobId=${encodeURIComponent(params.jobId)}`;
      }

      if (params.search) {
        url += `&search=${encodeURIComponent(params.search)}`;
      }

      if (params.type) {
        url += `&type=${encodeURIComponent(params.type)}`;
      }

      if (params.buildingId) {
        url += `&buildingId=${encodeURIComponent(params.buildingId)}`;
      }

      const response = await api.get<DrawingPaginatedResponse>(url);

      return response.data;
    } catch (error) {
      console.error("Error fetching drawings:", error);
      throw error;
    }
  }

  // Legacy method for backward compatibility
  async getDiagrams(
    params: GetDrawingsParams,
  ): Promise<DiagramPaginatedResponse> {
    return this.getDrawings(params);
  }

  async getDrawing(drawingId: string): Promise<DrawingResponseType> {
    try {
      const response = await api.get<DrawingResponseType>(
        `/drawings/${drawingId}`,
      );

      return response.data;
    } catch (error) {
      console.error(`Error fetching drawing ${drawingId}:`, error);
      throw error;
    }
  }

  // Legacy method for backward compatibility
  async getDiagram(diagramId: string): Promise<DrawingResponseType> {
    return this.getDrawing(diagramId);
  }

  async createDrawing(drawingData: {
    name: string;
    jobId: string;
    extractedType: string;
    fileId?: string;
  }): Promise<DrawingResponseType> {
    try {
      const payload: DrawingCreateRequestType = {
        name: drawingData.name,
        jobId: drawingData.jobId,
        extractedType: drawingData.extractedType,
        ...(drawingData.fileId && { fileId: drawingData.fileId }),
      };

      const response = await api.post<DrawingResponseType>(
        "/drawings",
        payload,
      );

      return response.data;
    } catch (error) {
      console.error("Error creating drawing:", error);
      throw error;
    }
  }

  // Legacy method for backward compatibility
  async createDiagram(diagramData: {
    name: string;
    jobId: string;
    extractedType: string;
    fileId?: string;
  }): Promise<DrawingResponseType> {
    return this.createDrawing(diagramData);
  }

  async updateDrawing(
    drawingId: string,
    drawingData: DrawingUpdateRequestType,
  ): Promise<DrawingResponseType> {
    try {
      const response = await api.patch<DrawingResponseType>(
        `/drawings/${drawingId}`,
        drawingData,
      );

      return response.data;
    } catch (error) {
      console.error(`Error updating drawing ${drawingId}:`, error);
      throw error;
    }
  }

  // Legacy method for backward compatibility
  async updateDiagram(
    diagramId: string,
    diagramData: DiagramUpdateRequestType,
  ): Promise<DrawingResponseType> {
    return this.updateDrawing(diagramId, diagramData);
  }

  async deleteDrawing(drawingId: string): Promise<void> {
    try {
      await api.delete(`/drawings/${drawingId}`);
    } catch (error) {
      console.error(`Error deleting drawing ${drawingId}:`, error);
      throw error;
    }
  }

  async softDeleteDrawing(drawingId: string): Promise<void> {
    try {
      await api.patch(`/drawings/${drawingId}`, { deletedAt: new Date() });
    } catch (error) {
      console.error(`Error soft deleting drawing ${drawingId}:`, error);
      throw error;
    }
  }

  // Legacy methods for backward compatibility
  async deleteDiagram(diagramId: string): Promise<void> {
    return this.deleteDrawing(diagramId);
  }

  async softDeleteDiagram(diagramId: string): Promise<void> {
    return this.softDeleteDrawing(diagramId);
  }
}

// Primary export using drawing terminology
export const drawingService = new DrawingService();

// Legacy exports for backward compatibility
export const diagramService = drawingService;
export { DrawingService as DiagramService };

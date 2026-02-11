import api from "./_api";

interface BoundingBoxDto {
  top_left: { x: number; y: number };
  bottom_right: { x: number; y: number };
}

interface DrawingFigureUpdateRequest {
  bboxRelative?: BoundingBoxDto;
  pointsPt?: number[]; // Polygon points array [x1, y1, x2, y2, ...]
}

interface DrawingEquipmentUpdateRequest {
  drawingId: string;
  equipmentId: string;
  bboxRelative?: BoundingBoxDto;
  pointsPt?: number[]; // Polygon points array [x1, y1, x2, y2, ...]
}

interface DrawingRoomUpdateRequest {
  bboxRelative?: BoundingBoxDto;
  pointsPt?: number[]; // Polygon points array [x1, y1, x2, y2, ...]
}

interface DrawingFloorUpdateRequest {
  bboxRelative?: BoundingBoxDto;
}

interface EquipmentFigureUpdateRequest {
  bboxRelative?: BoundingBoxDto;
}

interface Bbox {
  topleft: { x: number; y: number };
  bottomright: { x: number; y: number };
}

class DrawingRelationService {
  // Convert internal bbox format to API format
  private convertBboxToApi(bbox: Bbox): BoundingBoxDto {
    return {
      top_left: bbox.topleft,
      bottom_right: bbox.bottomright,
    };
  }

  // Update drawing-figure relation
  async updateDrawingFigure(relationId: string, bbox: Bbox): Promise<void> {
    const updateData: DrawingFigureUpdateRequest = {
      bboxRelative: this.convertBboxToApi(bbox),
    };

    try {
      await api.patch(`/drawing-table-figure/${relationId}`, updateData);
    } catch (error) {
      console.error(
        `Error updating drawing-table-figure relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Delete drawing-figure relation
  async deleteDrawingFigure(relationId: string): Promise<void> {
    try {
      await api.delete(`/drawing-table-figure/${relationId}`);
    } catch (error) {
      console.error(
        `Error deleting drawing-figure relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Update drawing-equipment relation
  async updateDrawingEquipment(
    relationId: string,
    bbox: Bbox,
    drawingId: string,
    equipmentId: string,
  ): Promise<void> {
    const updateData: DrawingEquipmentUpdateRequest = {
      bboxRelative: this.convertBboxToApi(bbox),
      drawingId: drawingId,
      equipmentId: equipmentId,
    };

    try {
      await api.patch(`/drawing-equipment/${relationId}`, updateData);
    } catch (error) {
      console.error(
        `Error updating drawing-equipment relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Delete drawing-equipment relation
  async deleteDrawingEquipment(relationId: string): Promise<void> {
    try {
      await api.delete(`/drawing-equipment/${relationId}`);
    } catch (error) {
      console.error(
        `Error deleting drawing-equipment relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Update figure polygon points
  async updateFigurePolygon(
    relationId: string,
    pointsPt: number[],
  ): Promise<void> {
    const updateData: DrawingFigureUpdateRequest = {
      pointsPt,
    };

    try {
      await api.patch(`/drawing-table-figure/${relationId}`, updateData);
    } catch (error) {
      console.error(
        `Error updating drawing-table-figure polygon ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Update equipment polygon points
  async updateEquipmentPolygon(
    relationId: string,
    pointsPt: number[],
    drawingId: string,
    equipmentId: string,
  ): Promise<void> {
    const updateData: DrawingEquipmentUpdateRequest = {
      pointsPt,
      drawingId,
      equipmentId,
    };

    try {
      await api.patch(`/drawing-equipment/${relationId}`, updateData);
    } catch (error) {
      console.error(
        `Error updating drawing-equipment polygon ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Update drawing-room relation
  async updateDrawingRoom(
    relationId: string,
    bbox?: Bbox,
    pointsPt?: number[],
  ): Promise<void> {
    const updateData: DrawingRoomUpdateRequest = {};

    if (bbox) {
      updateData.bboxRelative = this.convertBboxToApi(bbox);
    }

    if (pointsPt) {
      updateData.pointsPt = pointsPt;
    }

    try {
      console.log(
        `Updating drawing-room relation ${relationId} with data:`,
        updateData,
      );
      await api.patch(`/drawing-room/${relationId}`, updateData);
    } catch (error: any) {
      console.error(
        `Error updating drawing-room relation ${relationId}:`,
        error,
      );

      // Add more specific error information
      if (error.response?.status === 404) {
        console.error(
          `Drawing-room relation ${relationId} not found in database`,
        );
        throw new Error(
          `Room relation not found. The relation may have been deleted or doesn't exist.`,
        );
      }

      throw error;
    }
  }

  // Delete drawing-room relation
  async deleteDrawingRoom(relationId: string): Promise<void> {
    try {
      console.log(`Deleting drawing-room relation ${relationId}`);
      await api.delete(`/drawing-room/${relationId}`);
    } catch (error: any) {
      console.error(
        `Error deleting drawing-room relation ${relationId}:`,
        error,
      );

      // Add more specific error information
      if (error.response?.status === 404) {
        console.error(
          `Drawing-room relation ${relationId} not found in database`,
        );
        throw new Error(
          `Room relation not found. The relation may have been deleted or doesn't exist.`,
        );
      }

      throw error;
    }
  }

  // Update drawing-floor relation
  async updateDrawingFloor(relationId: string, bbox: Bbox): Promise<void> {
    const updateData: DrawingFloorUpdateRequest = {
      bboxRelative: this.convertBboxToApi(bbox),
    };

    try {
      await api.patch(`/drawing-floors/${relationId}`, updateData);
    } catch (error) {
      console.error(
        `Error updating drawing-floor relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Delete drawing-floor relation
  async deleteDrawingFloor(relationId: string): Promise<void> {
    try {
      await api.delete(`/drawing-floors/${relationId}`);
    } catch (error) {
      console.error(
        `Error deleting drawing-floor relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Update equipment-figure relation (for Figure detail page)
  async updateEquipmentFigure(relationId: string, bbox: Bbox): Promise<void> {
    const updateData: EquipmentFigureUpdateRequest = {
      bboxRelative: this.convertBboxToApi(bbox),
    };

    try {
      await api.patch(`/equipment-figure/${relationId}`, updateData);
    } catch (error) {
      console.error(
        `Error updating equipment-figure relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Delete equipment-figure relation (for Figure detail page)
  async deleteEquipmentFigure(relationId: string): Promise<void> {
    try {
      await api.delete(`/equipment-figure/${relationId}`);
    } catch (error) {
      console.error(
        `Error deleting equipment-figure relation ${relationId}:`,
        error,
      );
      throw error;
    }
  }

  // Generic update method
  async updateBBox(
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
    bbox: Bbox,
    drawingId?: string,
    entityId?: string,
  ): Promise<void> {
    switch (type) {
      case "figure":
        return this.updateDrawingFigure(relationId, bbox);
      case "equipment":
        if (!drawingId || !entityId) {
          throw new Error(
            "drawingId and equipmentId are required for equipment updates",
          );
        }

        return this.updateDrawingEquipment(
          relationId,
          bbox,
          drawingId,
          entityId,
        );
      case "room":
        return this.updateDrawingRoom(relationId, bbox, undefined);
      case "floor":
        return this.updateDrawingFloor(relationId, bbox);
      default:
        throw new Error(`Unsupported relation type: ${type}`);
    }
  }

  // Update room polygon points
  async updateRoomPolygon(
    relationId: string,
    pointsPt: number[],
  ): Promise<void> {
    return this.updateDrawingRoom(relationId, undefined, pointsPt);
  }

  // Generic delete method
  async deleteBBox(
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
  ): Promise<void> {
    switch (type) {
      case "figure":
        return this.deleteDrawingFigure(relationId);
      case "equipment":
        return this.deleteDrawingEquipment(relationId);
      case "room":
        return this.deleteDrawingRoom(relationId);
      case "floor":
        return this.deleteDrawingFloor(relationId);
      default:
        throw new Error(`Unsupported relation type: ${type}`);
    }
  }

  // Generic update method for Figure detail page (equipment-figure relations)
  async updateFigureBBox(
    relationId: string,
    type: "equipment",
    bbox: Bbox,
  ): Promise<void> {
    switch (type) {
      case "equipment":
        return this.updateEquipmentFigure(relationId, bbox);
      default:
        throw new Error(`Unsupported relation type for figure page: ${type}`);
    }
  }

  // Generic delete method for Figure detail page (equipment-figure relations)
  async deleteFigureBBox(relationId: string, type: "equipment"): Promise<void> {
    switch (type) {
      case "equipment":
        return this.deleteEquipmentFigure(relationId);
      default:
        throw new Error(`Unsupported relation type for figure page: ${type}`);
    }
  }
}

export const drawingRelationService = new DrawingRelationService();

// Legacy export for backward compatibility
export const diagramRelationService = drawingRelationService;

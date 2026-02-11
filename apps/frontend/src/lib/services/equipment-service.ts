import api from "./_api";

import {
  EquipmentPaginatedResponseType,
  EquipmentExpandedResponseType,
  EquipmentCreateRequestType,
} from "@/types/equipment-types";

interface GetEquipmentsParams {
  jobId: string;
  page: number;
  countPerPage: number;
  search?: string; // For search term
  figureId?: string;
  roomId?: string;
  generationId?: string;
}

class EquipmentService {
  async getEquipments(
    params: GetEquipmentsParams,
  ): Promise<EquipmentPaginatedResponseType> {
    try {
      let url = `/equipments?page=${params.page}&countPerPage=${params.countPerPage}`;

      if (params.jobId) {
        url += `&jobId=${encodeURIComponent(params.jobId)}`;
      }

      if (params.search) {
        url += `&search=${params.search}`;
      }

      if (params.figureId) {
        url += `&figureId=${params.figureId}`;
      }

      if (params.roomId) {
        url += `&roomId=${params.roomId}`;
      }

      if (params.generationId) {
        url += `&generationId=${params.generationId}`;
      }

      const response = await api.get<EquipmentPaginatedResponseType>(url);

      if (response.data.items && response.data.meta) {
        return response.data;
      }

      return {
        items: [],
        meta: { page: 1, countPerPage: 10, totalCount: 0, totalPages: 1 },
      };
    } catch (error) {
      console.error("Error fetching equipments:", error);

      return {
        items: [],
        meta: { page: 1, countPerPage: 10, totalCount: 0, totalPages: 1 },
      };
    }
  }

  async createEquipment(jobId: string, data: EquipmentCreateRequestType) {
    try {
      const response = await api.post(`/equipments`, {
        ...data,
        jobId,
      });

      return response.data;
    } catch (error) {
      console.error("Error creating equipment:", error);
      throw error;
    }
  }

  async updateEquipment(
    equipmentId: string,
    data: Partial<EquipmentCreateRequestType>,
  ) {
    try {
      const response = await api.patch(`/equipments/${equipmentId}`, data);

      return response.data;
    } catch (error) {
      console.error("Error updating equipment:", error);
      throw error;
    }
  }

  async softDeleteEquipment(equipmentId: string) {
    try {
      const response = await api.post(`/equipments/${equipmentId}/soft-delete`);

      return response.data;
    } catch (error) {
      console.error("Error deleting equipment:", error);
      throw error;
    }
  }

  async getEquipment(
    equipmentId: string,
  ): Promise<EquipmentExpandedResponseType> {
    try {
      const response = await api.get<EquipmentExpandedResponseType>(
        `/equipments/${equipmentId}`,
      );

      if (response.data) {
        return response.data;
      }

      throw new Error("Failed to fetch equipment details");
    } catch (error) {
      console.error(`Error fetching equipment ${equipmentId}:`, error);
      throw error;
    }
  }
}

export const equipmentService = new EquipmentService();

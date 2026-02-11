import { AxiosInstance } from "axios";

import api from "./_api";

import {
  FloorCreateRequestType,
  FloorExpandedResponseType,
  FloorPaginatedRequestType,
  FloorPaginatedResponseType,
  FloorUpdateRequestType,
} from "@/types/floor-types";

class FloorService {
  constructor(private readonly api: AxiosInstance) {}

  async getFloors(
    params: FloorPaginatedRequestType,
  ): Promise<FloorPaginatedResponseType> {
    const response = await api.get<FloorPaginatedResponseType>("/floors", {
      params: {
        ...params,
        countPerPage: params.countPerPage ?? 10,
        page: params.page ?? 1,
      },
    });

    return response.data;
  }

  async getFloor(floorId: string): Promise<FloorExpandedResponseType> {
    const response = await api.get<FloorExpandedResponseType>(
      `/floors/${floorId}`,
    );

    return response.data;
  }

  async saveFloor(
    data: FloorCreateRequestType | FloorUpdateRequestType,
    id: string,
  ) {
    if (id) {
      return await api.patch(`/floors/${id}`, data);
    }

    return await api.post("/floors", data);
  }

  async deleteFloor(floorId: string) {
    return await api.delete(`/floors/${floorId}`);
  }
}

export const floorService = new FloorService(api);

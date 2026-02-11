import type {
  RoomResponseType,
  RoomExpandResponseType,
  RoomCreateRequestType,
  RoomUpdateRequestType,
  RoomPaginatedRequestType,
  RoomPaginatedResponseType,
} from "@/types/room-types";

import { AxiosInstance, AxiosResponse } from "axios";

import api from "./_api";

class RoomService {
  constructor(private readonly api: AxiosInstance) {}

  private readonly routePath = "/rooms";

  /**
   * Get rooms with pagination and filtering
   */
  async getRooms(
    params: RoomPaginatedRequestType,
  ): Promise<RoomPaginatedResponseType> {
    const response = await this.api.get<RoomPaginatedResponseType>(
      this.routePath,
      {
        params: {
          ...params,
          countPerPage: params.countPerPage ?? 10,
          page: params.page ?? 1,
        },
      },
    );

    return response.data;
  }

  /**
   * Get a single room by ID with expanded information
   */
  async getRoom(roomId: string): Promise<RoomExpandResponseType> {
    const response = await this.api.get<RoomExpandResponseType>(
      `${this.routePath}/${roomId}`,
    );

    return response.data;
  }

  /**
   * Save room (create or update based on roomId presence)
   */
  async saveRoom(
    data: RoomCreateRequestType | RoomUpdateRequestType,
    roomId: string | null,
  ): Promise<AxiosResponse<RoomResponseType>> {
    if (roomId) {
      return await this.api.patch<RoomResponseType>(
        `${this.routePath}/${roomId}`,
        data,
      );
    } else {
      return await this.api.post<RoomResponseType>(this.routePath, data);
    }
  }

  /**
   * Create a new room
   */
  async createRoom(
    data: RoomCreateRequestType,
  ): Promise<AxiosResponse<RoomResponseType>> {
    return await this.api.post<RoomResponseType>(this.routePath, data);
  }

  /**
   * Update an existing room
   */
  async updateRoom(
    roomId: string,
    data: RoomUpdateRequestType,
  ): Promise<AxiosResponse<RoomResponseType>> {
    return await this.api.patch<RoomResponseType>(
      `${this.routePath}/${roomId}`,
      data,
    );
  }

  /**
   * Hard delete a room
   */
  async deleteRoom(roomId: string): Promise<void> {
    await this.api.delete(`${this.routePath}/${roomId}`);
  }

  /**
   * Soft delete a room
   */
  async softDeleteRoom(roomId: string): Promise<void> {
    await this.api.post(`${this.routePath}/${roomId}/soft-delete`);
  }
}

export const roomService = new RoomService(api);

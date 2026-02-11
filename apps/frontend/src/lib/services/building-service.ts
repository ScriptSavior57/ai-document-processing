import type {
  BuildingCreateRequestType,
  BuildingPaginatedResponseType,
  BuildingResponseType,
  BuildingUpdateRequestType,
} from "@/types/building-types";

import { AxiosInstance } from "axios";

import api from "./_api";

class BuildingService {
  constructor(private readonly api: AxiosInstance) {}

  async getBuildings(
    page: number,
    countPerPage: number,
    expand: boolean = true,
    deleted: boolean = false,
    search?: string,
    sortBy?: string,
    jobId?: string,
  ) {
    return new Promise<BuildingPaginatedResponseType>(
      async (resolve, reject) => {
        const params = new URLSearchParams({
          page: page.toString(),
          countPerPage: countPerPage.toString(),
          expand: expand.toString(),
          deleted: deleted.toString(),
        });

        if (search) {
          params.append("search", search);
        }

        if (sortBy) {
          params.append("sortBy", sortBy);
        }

        if (jobId) {
          params.append("jobId", jobId);
        }

        this.api
          .get<BuildingPaginatedResponseType>(`/buildings?${params.toString()}`)
          .then((response) => {
            resolve(response.data);
          })
          .catch((error) => {
            reject(error);
          });
      },
    );
  }

  async createBuilding(building: BuildingCreateRequestType) {
    return new Promise<BuildingResponseType>(async (resolve, reject) => {
      this.api
        .post<BuildingResponseType>("/buildings", building)
        .then((response) => {
          resolve(response.data);
        })
        .catch((error) => {
          reject(error);
        });
    });
  }

  async getBuilding(id: string) {
    return new Promise<BuildingResponseType>(async (resolve, reject) => {
      try {
        const response = await this.api.get(`/buildings/${id}`);

        if (response.data && response.data.data) {
          resolve(response.data.data);
        } else {
          resolve(response.data);
        }
      } catch (error) {
        reject(error);
      }
    });
  }

  async updateBuilding(id: string, building: BuildingUpdateRequestType) {
    return new Promise<BuildingResponseType>(async (resolve, reject) => {
      try {
        const buildingWithId = {
          ...building,
          id: id,
        };

        const response = await this.api.patch(
          `/buildings/${id}`,
          buildingWithId,
        );

        if (response.data && response.data.data) {
          resolve(response.data.data);
        } else {
          resolve(response.data);
        }
      } catch (error) {
        reject(error);
      }
    });
  }

  async deleteBuilding(id: string) {
    return new Promise<void>(async (resolve, reject) => {
      try {
        await this.api.delete(`/buildings/${id}`);
        resolve();
      } catch (error) {
        reject(error);
      }
    });
  }

  async softDeleteBuilding(id: string) {
    return new Promise<void>(async (resolve, reject) => {
      try {
        await this.api.post(`/buildings/${id}/soft-delete`);
        resolve();
      } catch (error) {
        reject(error);
      }
    });
  }
}

export const buildingService = new BuildingService(api);

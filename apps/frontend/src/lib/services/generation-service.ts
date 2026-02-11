import { AxiosInstance } from "axios";

import api from "./_api";

interface GenerationResponseType {
  id: string;
  jobId?: string;
  createdAt?: string;
  updatedAt?: string;
}

interface GenerationPaginatedResponseType {
  items: GenerationResponseType[];
  meta: {
    page: number;
    countPerPage: number;
    totalPages: number;
    totalCount: number;
  };
}

class GenerationService {
  constructor(private readonly api: AxiosInstance) {}

  async getGenerations(
    page: number = 1,
    countPerPage: number = 100,
    jobId?: string,
  ): Promise<GenerationPaginatedResponseType> {
    try {
      const params: {
        page: number;
        countPerPage: number;
        jobId?: string;
      } = {
        page,
        countPerPage,
      };

      if (jobId) {
        params.jobId = jobId;
      }

      const response = await this.api.get<GenerationPaginatedResponseType>(
        "/generations",
        { params },
      );

      return response.data;
    } catch (error) {
      console.error("Error fetching generations:", error);

      return {
        items: [],
        meta: {
          page: 1,
          countPerPage: countPerPage,
          totalPages: 1,
          totalCount: 0,
        },
      };
    }
  }

  async getGeneration(id: string): Promise<GenerationResponseType | null> {
    try {
      const response = await this.api.get<GenerationResponseType>(
        `/generations/${id}`,
      );

      return response.data;
    } catch (error) {
      console.error("Error fetching generation:", error);

      return null;
    }
  }
}

export const generationService = new GenerationService(api);
export type { GenerationResponseType, GenerationPaginatedResponseType };

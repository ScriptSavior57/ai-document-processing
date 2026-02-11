import type {
  TableFigureCreateRequestType,
  TableFigureExpandedResponseType,
  TableFigurePaginatedResponseType,
  TableFigureResponseType,
  TableFigureUpdateRequestType,
} from "@/types/table-figure-types";

import { AxiosInstance } from "axios";

import api from "./_api";

class TableFigureService {
  constructor(private readonly api: AxiosInstance) {}

  async getTableFigures(
    page: number,
    countPerPage: number,
    jobId?: string,
    search?: string,
  ) {
    try {
      let url = `/table-figures?page=${page}&countPerPage=${countPerPage}`;

      if (jobId) {
        url += `&jobId=${jobId}`;
      }

      if (search) {
        url += `&search=${encodeURIComponent(search)}`;
      }

      const response =
        await this.api.get<TableFigurePaginatedResponseType>(url);

      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async createTableFigure(tableFigure: TableFigureCreateRequestType) {
    try {
      const response = await this.api.post<TableFigureResponseType>(
        "/table-figures",
        tableFigure,
      );

      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async getTableFigure(id: string) {
    try {
      const response = await this.api.get<TableFigureExpandedResponseType>(
        `/table-figures/${id}`,
      );

      if (response.data) {
        return response.data;
      }

      throw new Error("Failed to fetch table figure details");
    } catch (error) {
      throw error;
    }
  }

  async updateTableFigure(
    id: string,
    tableFigure: TableFigureUpdateRequestType,
  ) {
    try {
      const response = await this.api.patch<TableFigureResponseType>(
        `/table-figures/${id}`,
        tableFigure,
      );

      if (response.data) {
        return response.data;
      }

      throw new Error("Failed to update table figure");
    } catch (error) {
      throw error;
    }
  }

  async deleteTableFigure(id: string) {
    try {
      const response = await this.api.delete(`/table-figures/${id}`);

      return response.data;
    } catch (error) {
      throw error;
    }
  }
}

export const tableFigureService = new TableFigureService(api);

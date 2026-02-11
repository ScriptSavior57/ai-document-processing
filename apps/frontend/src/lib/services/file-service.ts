import type {
  FilePaginatedResponseType,
  FileUpdateMetadataType,
  FileUpdateRequestType,
} from "@/types/file-types";

import api from "./_api";

export const fileService = {
  getFiles: async (
    page: number,
    countPerPage: number,
    search: string,
    buildingId: string,
  ) => {
    const params = {
      page: page || 1,
      countPerPage: countPerPage || 10,
      search: search || "",
      building_id: buildingId,
    };

    try {
      const response = await api.get<FilePaginatedResponseType>("/files", {
        params,
      });

      return response.data;
    } catch (error) {
      throw error;
    }
  },

  uploadFiles: async (
    files: File[],
    buildingId: string,
    type: string,
    jobId?: string,
  ) => {
    const formData = new FormData();

    files.forEach((file) => {
      formData.append("files", file);
    });
    formData.append("type", type);

    const url = jobId
      ? `/files/upload/building/${buildingId}?job_id=${jobId}`
      : `/files/upload/building/${buildingId}`;

    const response = await api.post(url, formData);

    return response.data;
  },

  updateFile: async (id: string, file: File) => {
    const formData = new FormData();

    formData.append("file", file);

    try {
      const response = await api.patch(`/files/${id}`, formData);

      return response.data;
    } catch (error) {
      throw error;
    }
  },

  updateFileMetadata: async (id: string, metadata: FileUpdateMetadataType) => {
    const formData = new FormData();

    if (metadata.fileName) {
      formData.append("fileName", metadata.fileName);
    }
    if (metadata.contentType) {
      formData.append("contentType", metadata.contentType);
    }
    if (metadata.type) {
      formData.append("type", metadata.type);
    }

    try {
      const response = await api.patch(`/files/${id}`, formData);

      return response.data;
    } catch (error) {
      throw error;
    }
  },

  updateFileWithMetadata: async (
    id: string,
    request: FileUpdateRequestType,
  ) => {
    const formData = new FormData();

    if (request.file) {
      formData.append("file", request.file);
    }

    if (request.metadata?.fileName) {
      formData.append("fileName", request.metadata.fileName);
    }
    if (request.metadata?.contentType) {
      formData.append("contentType", request.metadata.contentType);
    }
    if (request.metadata?.type) {
      formData.append("type", request.metadata.type);
    }

    try {
      const response = await api.patch(`/files/${id}`, formData);

      return response.data;
    } catch (error) {
      throw error;
    }
  },

  deleteFile: async (id: string) => {
    try {
      const response = await api.post(`/files/${id}/soft-delete`);

      return response.data;
    } catch (error) {
      throw error;
    }
  },

  downloadFile: async (id: string) => {
    try {
      const response = await api.get(`/files/download/${id}`, {
        responseType: "blob",
      });

      return response.data;
    } catch (error) {
      throw error;
    }
  },
};

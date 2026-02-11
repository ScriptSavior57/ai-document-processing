import type {
  JobResponseType,
  JobCreateRequestType,
  JobUpdateRequestType,
  JobPaginatedRequestType,
  JobSummaryResponseType,
  JobPaginatedResponseType,
  JobDetailedResponseType,
  JobGenerationStatusResponseType,
  JobSetupRequestType,
} from "@/types/job-types";

import { AxiosInstance } from "axios";

import api from "./_api";

class JobService {
  constructor(private readonly api: AxiosInstance) {}

  private readonly routePath = "/jobs";

  /**
   * Get jobs with pagination and filtering
   */
  async getJobs(
    params: JobPaginatedRequestType = {},
  ): Promise<JobPaginatedResponseType> {
    const requestParams = {
      ...params,
      countPerPage: params.countPerPage ?? 10,
      page: params.page ?? 1,
      expand: params.expand ?? true,
    };

    console.log("Job service API params:", requestParams);

    const response = await this.api.get<JobPaginatedResponseType>(
      this.routePath,
      {
        params: requestParams,
        paramsSerializer: {
          serialize: (params: Record<string, any>) => {
            const searchParams = new URLSearchParams();

            console.log("Serializing params:", params);

            for (const [key, value] of Object.entries(params)) {
              if (value === null || value === undefined) {
                continue;
              }

              if (Array.isArray(value)) {
                // For arrays, add each value as a separate parameter (no brackets)
                value.forEach((item) => {
                  if (item !== null && item !== undefined) {
                    searchParams.append(key, String(item));
                  }
                });
              } else {
                searchParams.append(key, String(value));
              }
            }

            const queryString = searchParams.toString();

            console.log("Final query string:", queryString);

            return queryString;
          },
        },
      },
    );

    return response.data;
  }

  /**
   * Get a single job by ID with detailed information
   */
  async getJob(id: string): Promise<JobDetailedResponseType> {
    const response = await this.api.get<JobDetailedResponseType>(
      `${this.routePath}/${id}`,
      {
        params: {
          expand: true,
        },
      },
    );

    return response.data;
  }

  /**
   * Get job generation status
   */
  async getJobGenerationStatus(
    id: string,
  ): Promise<JobGenerationStatusResponseType> {
    const response = await this.api.get<JobGenerationStatusResponseType>(
      `${this.routePath}/${id}/generation_status`,
    );

    return response.data;
  }

  /**
   * Create a new job
   */
  async createJob(job: JobCreateRequestType): Promise<JobResponseType> {
    const response = await this.api.post<JobResponseType>(this.routePath, job);

    return response.data;
  }

  /**
   * Update an existing job
   */
  async updateJob(
    id: string,
    job: JobUpdateRequestType,
  ): Promise<JobResponseType> {
    const jobWithId = {
      ...job,
      id: id,
    };

    const response = await this.api.patch(`${this.routePath}/${id}`, jobWithId);

    // Handle different response structures
    if (response.data && response.data.data) {
      return response.data.data;
    } else {
      return response.data;
    }
  }

  /**
   * Save job (create or update based on ID presence)
   */
  saveJob(
    params: JobCreateRequestType | JobUpdateRequestType,
    id?: string,
  ): Promise<JobResponseType> {
    if (id) {
      return this.updateJob(id, params as JobUpdateRequestType);
    } else {
      return this.createJob(params as JobCreateRequestType);
    }
  }

  /**
   * Soft delete a job
   */
  async deleteJob(id: string): Promise<JobResponseType> {
    const response = await this.api.post<JobResponseType>(
      `${this.routePath}/${id}/soft-delete`,
    );

    return response.data;
  }

  /**
   * Trigger data structure analysis for a job
   */
  async triggerDataStructureAnalysis(
    jobId: string,
    generationId: string,
  ): Promise<{ success: boolean; message?: string }> {
    await this.api.post(`${this.routePath}/${jobId}/analyze`, {
      generation_id: generationId,
      metadata: {},
    });

    return { success: true, message: "Analysis triggered successfully" };
  }

  async getSummaryData(id: string): Promise<JobSummaryResponseType> {
    return new Promise<JobSummaryResponseType>(async (resolve, reject) => {
      try {
        const response = await api.get<JobSummaryResponseType>(
          `${this.routePath}/${id}/summary`,
        );

        if (response.data) {
          resolve(response.data);
        } else {
          reject(new Error("No summary data received"));
        }
      } catch (error) {
        reject(error);
      }
    });
  }

  /**
   * Download job summary as Excel file
   */
  async downloadSummaryExcel(
    id: string,
    diagramTypes: string[],
  ): Promise<void> {
    // Build query parameters
    const params = new URLSearchParams();

    diagramTypes.forEach((type) => {
      params.append("diagram_types", type);
    });

    const response = await this.api.get(
      `${this.routePath}/${id}/summary/excel?${params.toString()}`,
      {
        responseType: "blob",
      },
    );

    // Create blob link to download
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement("a");

    link.href = url;

    // Get filename from response headers or use default with proper format
    const contentDisposition =
      response.headers["content-disposition"] ||
      response.headers["Content-Disposition"];
    const now = new Date();
    const timestamp = now
      .toISOString()
      .slice(0, 19)
      .replace(/[-:T]/g, "")
      .replace(/(\d{8})(\d{6})/, "$1-$2");
    let filename = `analyze-${id}-${timestamp}.xlsx`;

    console.log("All response headers:", response.headers);

    if (contentDisposition) {
      console.log("Content-Disposition header:", contentDisposition);

      // Try multiple regex patterns to extract filename
      const patterns = [
        /filename\*=UTF-8''([^;]+)/,
        /filename="([^"]+)"/,
        /filename=([^;]+)/,
      ];

      for (const pattern of patterns) {
        const match = contentDisposition.match(pattern);

        if (match && match[1]) {
          filename = decodeURIComponent(match[1].trim());
          console.log("Extracted filename:", filename);
          break;
        }
      }
    } else {
      console.log("No Content-Disposition header found");
    }

    console.log("Final filename:", filename);

    link.setAttribute("download", filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  }

  async setupJob(
    jobId: string,
    data: JobSetupRequestType,
  ): Promise<{ message: string }> {
    const response = await this.api.post(`/jobs/${jobId}/setup`, data);

    return response.data;
  }
}

export const jobService = new JobService(api);

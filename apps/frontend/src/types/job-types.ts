import { components } from "@/types/swagger/schema";

// Job Status Types
export type JobStatus = "NEW" | "WIP" | "DONE";

export interface JobPaginatedRequestType {
  page?: number;
  countPerPage?: number;
  search?: string | null;
  searchType?: string;
  expand?: boolean;
  deleted?: boolean;
  sortBy?: string;
}

export type JobPaginatedResponseType =
  components["schemas"]["ApplicationJobPaginatedResponseDto"];

export type JobResponseType =
  components["schemas"]["ApplicationJobResponseDto"];

export type JobSimpleResponseType =
  components["schemas"]["ApplicationJobSimpleResponseDto"];

export type JobExpandResponseType =
  components["schemas"]["ApplicationJobExpandResponseDto"] & {
    generationStatus?: GenerationStatus;
  };

export type JobDetailedResponseType =
  components["schemas"]["ApplicationJobDetailedResponseDto"] & {
    currentUserRelationType?: "PJC" | "JOB_PJC" | "STAFF";
    isJobPjc?: boolean;
    jobCode?: string | null;
    jvmClientCode?: string | null;
    clientName?: string | null;
    pjcUsers?: string[];
    jobPjcUsers?: string[];
    staffUsers?: string[];
    pjcUserIds?: string[];
    jobPjcUserIds?: string[];
    staffUserIds?: string[];
  };

export type JobCreateRequestType =
  components["schemas"]["ApplicationJobCreateRequestDto"];

export type JobUpdateRequestType =
  components["schemas"]["ApplicationJobUpdateRequestDto"];

// Generation Status Types
export type GenerationStatus = "not_generated" | "running" | "success" | "fail";

export type JobGenerationStatusResponseType = {
  status: GenerationStatus;
};

// Summary Types
export type DiagramTypeSummaryType = {
  design: number;
  structure: number;
  electrical: number;
  mechanical: number;
  other: number;
  total: number;
};

export type JobSummaryResponseType = {
  job_name: string;
  extraction_date?: string;
  source_files: string[];
  source_files_by_type?: { [key: string]: string[] };
  buildings: string[];
  drawings: DiagramTypeSummaryType;
  table_figures: DiagramTypeSummaryType;
  floors: DiagramTypeSummaryType;
  rooms: DiagramTypeSummaryType;
  equipments: DiagramTypeSummaryType;
};

export type JobSetupRequestType = {
  buildingIds: string[];
  jobPjcUserIds: string[];
  userIds: string[];
};

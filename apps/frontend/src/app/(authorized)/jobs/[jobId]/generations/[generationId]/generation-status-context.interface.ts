import type {
  GenerationStatus,
  JobDetailedResponseType,
} from "@/types/job-types";

export interface GenerationStatusContextType {
  generationStatus: GenerationStatus | null;
  jobData: JobDetailedResponseType | null;
  isLoading: boolean;
  error: string | null;
  jobId: string | null;
  generationId: string | null;
}

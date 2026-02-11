"use client";

import type { GenerationStatusContextType } from "./generation-status-context.interface";
import type {
  GenerationStatus,
  JobDetailedResponseType,
} from "@/types/job-types";

import React, {
  createContext,
  useState,
  useEffect,
  ReactNode,
  useContext,
} from "react";
import { useParams } from "next/navigation";

import { jobService } from "@/lib/services/job-service";

const GenerationStatusContext = createContext<GenerationStatusContextType>({
  generationStatus: null,
  jobData: null,
  isLoading: true,
  error: null,
  jobId: null,
  generationId: null,
});

export const GenerationStatusProvider = ({
  children,
}: {
  children: ReactNode;
}) => {
  const params = useParams();
  const [generationStatus, setGenerationStatus] =
    useState<GenerationStatus | null>(null);
  const [jobData, setJobData] = useState<JobDetailedResponseType | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const jobId = (params.jobId as string) || null;
  const generationId = (params.generationId as string) || null;

  useEffect(() => {
    if (!jobId) {
      setIsLoading(false);

      return;
    }

    const checkGenerationStatus = async () => {
      try {
        setIsLoading(true);
        setError(null);

        // Fetch both job data and generation status in parallel
        const [jobResponse, statusResponse] = await Promise.all([
          jobService.getJob(jobId),
          jobService.getJobGenerationStatus(jobId),
        ]);

        console.log(`Job ${jobId} generation status:`, statusResponse.status);
        console.log(`Job ${jobId} job status:`, jobResponse.status);

        setJobData(jobResponse);
        setGenerationStatus(statusResponse.status);
      } catch (err) {
        console.error("Failed to fetch job generation status", err);
        setError("Failed to check job generation status");
      } finally {
        setIsLoading(false);
      }
    };

    // Execute immediately
    checkGenerationStatus();
  }, [jobId]);

  return (
    <GenerationStatusContext.Provider
      value={{
        generationStatus,
        jobData,
        isLoading,
        error,
        jobId,
        generationId,
      }}
    >
      {children}
    </GenerationStatusContext.Provider>
  );
};

export const useGenerationStatus = () => {
  const context = useContext(GenerationStatusContext);

  if (!context) {
    throw new Error(
      "useGenerationStatus must be used within a GenerationStatusProvider",
    );
  }

  return context;
};

export default GenerationStatusContext;

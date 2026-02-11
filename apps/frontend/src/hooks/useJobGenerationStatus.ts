import type {
  GenerationStatus,
  JobDetailedResponseType,
} from "@/types/job-types";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";

import { jobService } from "@/lib/services/job-service";

interface UseJobGenerationStatusOptions {
  redirectOnNotGenerated?: boolean;
  redirectOnFail?: boolean;
  redirectPath?: string;
}

export function useJobGenerationStatus(
  options: UseJobGenerationStatusOptions = {},
) {
  const {
    redirectOnNotGenerated = true,
    redirectOnFail = true,
    redirectPath = "/",
  } = options;

  const params = useParams();
  const router = useRouter();
  const [generationStatus, setGenerationStatus] =
    useState<GenerationStatus | null>(null);
  const [jobData, setJobData] = useState<JobDetailedResponseType | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const jobId = params.jobId as string;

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

        // Check if we need to redirect based on status - use replace for immediate redirect
        if (
          redirectOnNotGenerated &&
          statusResponse.status === "not_generated"
        ) {
          console.log(`Redirecting to ${redirectPath} - job not generated`);
          router.replace(redirectPath);

          return;
        }

        if (redirectOnFail && statusResponse.status === "fail") {
          console.log(`Redirecting to ${redirectPath} - job generation failed`);
          router.replace(redirectPath);

          return;
        }
      } catch (err) {
        console.error("Failed to fetch job generation status", err);
        setError("Failed to check job generation status");

        // On error, redirect to be safe - use replace for immediate redirect
        if (redirectOnNotGenerated) {
          console.log(`Redirecting to ${redirectPath} - error occurred`);
          router.replace(redirectPath);
        }
      } finally {
        setIsLoading(false);
      }
    };

    // Execute immediately
    checkGenerationStatus();
  }, [jobId, redirectOnNotGenerated, redirectOnFail, redirectPath, router]);

  return {
    generationStatus,
    jobData,
    isLoading,
    error,
    jobId,
  };
}

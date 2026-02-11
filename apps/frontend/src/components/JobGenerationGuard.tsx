"use client";

import { ReactNode, useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { Card, CardBody, addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import { useJobGenerationStatus } from "@/hooks/useJobGenerationStatus";
import LoadingIndicator from "@/components/common/loading-indicator";

interface JobGenerationGuardProps {
  children: ReactNode;
  redirectOnNotGenerated?: boolean;
  redirectOnFail?: boolean;
  redirectPath?: string;
  showLoadingSpinner?: boolean;
  loadingMessage?: string;
}

export function JobGenerationGuard({
  children,
  redirectOnNotGenerated = true,
  redirectOnFail = true,
  redirectPath,
  loadingMessage,
}: JobGenerationGuardProps) {
  const router = useRouter();
  const { t } = useTranslation("common"); // Use your preferred namespace
  const [isInitializing, setIsInitializing] = useState(true);

  // Default redirect path when generation is not present: go back to job list
  const defaultRedirectPath = redirectPath || "/";

  const { generationStatus, isLoading, error } = useJobGenerationStatus({
    redirectOnNotGenerated,
    redirectOnFail,
    redirectPath: defaultRedirectPath,
  });

  const hasShownToast = useRef(false);

  // Toast and redirect for not_generated status
  useEffect(() => {
    if (
      generationStatus === "not_generated" &&
      redirectOnNotGenerated &&
      !hasShownToast.current &&
      generationStatus !== null
    ) {
      hasShownToast.current = true;
      addToast({
        title: t("jobNotGeneratedTitle", "Job Not Generated"),
        description: t(
          "jobNotGenerated",
          "This job has not been generated yet. Please generate the job first.",
        ),
        timeout: 5000,
        color: "warning",
      });
      const timeout = setTimeout(() => {
        router.replace(defaultRedirectPath);
      }, 5000);

      return () => clearTimeout(timeout);
    }
  }, [
    generationStatus,
    redirectOnNotGenerated,
    router,
    defaultRedirectPath,
    t,
  ]);

  // Set initializing to false after a brief delay to ensure immediate loading state
  useEffect(() => {
    const timer = setTimeout(() => {
      setIsInitializing(false);
    }, 50); // Very short delay to ensure immediate loading state

    return () => clearTimeout(timer);
  }, []);

  // Always show loading spinner while checking status, initializing, or if we need to redirect
  if (
    isInitializing ||
    isLoading ||
    (redirectOnNotGenerated && generationStatus === "not_generated") ||
    (redirectOnFail && generationStatus === "fail")
  ) {
    return (
      <div className="flex h-full w-full items-center justify-center">
        <div className="flex flex-col items-center mb-4">
          <LoadingIndicator size="lg" />
          <div className="text-gray-500">
            {loadingMessage || t("loading", { ns: "common" })}
          </div>
        </div>
      </div>
    );
  }

  // Show error message if there was an error
  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Card className="w-full max-w-md">
          <CardBody className="flex flex-col items-center gap-4 p-8">
            <div className="text-danger text-center">
              <p className="font-semibold">Error</p>
              <p className="text-sm">{error}</p>
            </div>
          </CardBody>
        </Card>
      </div>
    );
  }

  // // Check for status mismatch: job is DONE but generation is not success
  // if (
  //   jobData &&
  //   jobData.status === "DONE" &&
  //   generationStatus !== "success"
  // ) {
  //   return (
  //     <div className="flex items-center justify-center min-h-[400px]">
  //       <Card className="w-full max-w-md">
  //         <CardBody className="flex flex-col items-center gap-4 p-8">
  //           <div className="text-warning text-center">
  //             <p className="font-semibold">
  //               {t("JobstatusMismatchTitle", "Job Status Mismatch")}
  //             </p>
  //             <p className="text-sm">
  //               {t(
  //                 "JobstatusMismatch",
  //                 "Job status is DONE but latest generation is not triggered yet. Please regenerate the job.",
  //               )}
  //             </p>
  //           </div>
  //         </CardBody>
  //       </Card>
  //     </div>
  //   );
  // }

  // If we're not redirecting and the status is not_generated, show a message
  if (!redirectOnNotGenerated && generationStatus === "not_generated") {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Card className="w-full max-w-md">
          <CardBody className="flex flex-col items-center gap-4 p-8">
            <div className="text-warning text-center">
              <p className="font-semibold">
                {t("jobNotGeneratedTitle", "Job Not Generated")}
              </p>
              <p className="text-sm">
                {t(
                  "jobNotGenerated",
                  "This job has not been generated yet. Please generate the job first.",
                )}
              </p>
            </div>
          </CardBody>
        </Card>
      </div>
    );
  }

  // If we're not redirecting and the status is fail, show a message
  if (!redirectOnFail && generationStatus === "fail") {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Card className="w-full max-w-md">
          <CardBody className="flex flex-col items-center gap-4 p-8">
            <div className="text-danger text-center">
              <p className="font-semibold">
                {t("jobGenerationFailedTitle", "Generation Failed")}
              </p>
              <p className="text-sm">
                {t(
                  "jobGenerationFailed",
                  "Job generation failed. Please try generating the job again.",
                )}
              </p>
            </div>
          </CardBody>
        </Card>
      </div>
    );
  }

  // Render children only if all checks pass and we're not redirecting
  return <>{children}</>;
}

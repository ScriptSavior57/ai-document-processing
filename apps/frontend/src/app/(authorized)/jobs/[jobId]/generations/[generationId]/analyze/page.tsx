"use client";

import type { FileResponseType } from "@/types/file-types";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardBody, CardHeader, addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import { useAnalyze } from "./analyze-context";

import { jobService } from "@/lib/services/job-service";
import { buildingService } from "@/lib/services/building-service";
import { fileService } from "@/lib/services/file-service";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { JobFillIcon } from "@/components/icons";
import { Heading } from "@/components/common/heading";
import { PrimaryButton } from "@/components/common/button";
import LoadingScreen from "@/components/common/loading-screen";
import ConfirmDialog from "@/components/common/confirm-dialog";

export default function JobAnalyzePage() {
  const router = useRouter();
  const { job, summaryData, jobId, generationId } = useAnalyze();
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [showSuccessDialog, setShowSuccessDialog] = useState(false);
  const [checkingGenerationStatus, setCheckingGenerationStatus] =
    useState(true);
  const [showAllFiles, setShowAllFiles] = useState(false);
  const [attachedFiles, setAttachedFiles] = useState<FileResponseType[]>([]);
  const [loadingFiles, setLoadingFiles] = useState(false);
  const { t } = useTranslation("analyze");
  const { t: tJob } = useTranslation("jobs");
  const { t: tCommon } = useTranslation("common");

  // Dynamic breadcrumb configuration
  const dynamicBreadcrumbs = () => [
    { title: tJob("jobManagement"), path: "/" },
    {
      title: job?.name || jobId,
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
    {
      title: t("title"),
      path: `/jobs/${jobId}/generations/${generationId}/analyze`,
    },
  ];

  const breadcrumbItems = dynamicBreadcrumbs();

  // Fetch buildings and attached files
  useEffect(() => {
    const fetchBuildingsAndFiles = async () => {
      if (!jobId) return;

      setLoadingFiles(true);

      try {
        // First, get buildings for this job
        const buildingsResponse = await buildingService.getBuildings(
          1,
          1000,
          true,
          false,
          undefined,
          undefined,
          jobId,
        );

        const jobBuildings = buildingsResponse.items || [];

        // Then, get files for each building
        const allFiles: FileResponseType[] = [];

        for (const building of jobBuildings) {
          try {
            const filesResponse = await fileService.getFiles(
              1,
              1000,
              "",
              building.id,
            );

            allFiles.push(...(filesResponse.items || []));
          } catch (error) {
            console.error(
              `Failed to load files for building ${building.id}:`,
              error,
            );
          }
        }

        setAttachedFiles(allFiles);
      } catch (error) {
        console.error("Failed to fetch buildings and files:", error);
        setAttachedFiles([]);
      } finally {
        setLoadingFiles(false);
      }
    };

    fetchBuildingsAndFiles();
  }, [jobId]);

  // Helper functions
  const formatDate = (dateString?: string) => {
    if (!dateString) return new Date().toLocaleDateString("ja-JP");

    return new Date(dateString).toLocaleDateString("ja-JP");
  };

  const getDiagramTypeLabel = (type: string) => {
    const labels: { [key: string]: string } = {
      design: t("design"),
      structure: t("structure"),
      electrical: t("electrical"),
      mechanical: t("mechanical"),
      other: t("other"),
    };

    return labels[type as keyof typeof labels] || type;
  };

  // Group attached files by type
  const groupFilesByType = (files: FileResponseType[]) => {
    const grouped: { [key: string]: FileResponseType[] } = {
      design: [],
      structure: [],
      electrical: [],
      mechanical: [],
      other: [],
    };

    files.forEach((file) => {
      const type = file.type || "other";

      if (grouped[type]) {
        grouped[type].push(file);
      } else {
        grouped["other"].push(file);
      }
    });

    return grouped;
  };

  // Check generation status and redirect if needed
  useEffect(() => {
    const checkGenerationStatusAndRedirect = async () => {
      if (!jobId || typeof jobId !== "string") return;

      setCheckingGenerationStatus(true);
      try {
        const statusData = await jobService.getJobGenerationStatus(jobId);

        // If status is not "not_generated" or "fail", redirect to job detail
        if (
          statusData.status !== "not_generated" &&
          statusData.status !== "fail"
        ) {
          router.push(`/jobs/${jobId}/generations/${generationId}`);

          return;
        }
      } catch (error) {
        console.error("Failed to fetch generation status:", error);
        // On error, allow staying on the page (assume not_generated)
      } finally {
        setCheckingGenerationStatus(false);
      }
    };

    checkGenerationStatusAndRedirect();
  }, [jobId, router, generationId]);

  const handleStartAnalyzing = async () => {
    try {
      // Show Full Screen Loading
      setIsAnalyzing(true);

      // Call Start Analyze API
      await jobService.triggerDataStructureAnalysis(jobId, generationId);

      // On API success - show success dialog
      setShowSuccessDialog(true);
    } catch (error: unknown) {
      // On API fail - show toast and stay at screen
      console.error(t("errors.failedToStartAnalysis"), error);

      let errorMessage = t("toast.startFailed");

      // Enhanced error handling
      if (error && typeof error === "object" && "response" in error) {
        const axiosError = error as {
          response?: { status: number; data?: { message?: string } };
        };

        if (axiosError.response) {
          if (axiosError.response.status === 401) {
            errorMessage = t("errors.failedToStartAnalysis");
          } else if (axiosError.response.status === 403) {
            errorMessage = t("errors.failedToStartAnalysis");
          } else if (axiosError.response.status === 500) {
            errorMessage = t("errors.unexpectedError");
          } else if (axiosError.response.data?.message) {
            errorMessage = axiosError.response.data.message;
          }
        }
      } else if (error && typeof error === "object" && "request" in error) {
        errorMessage = t("errors.networkError");
      }

      addToast({
        timeout: 4000,
        title: t("toast.startFailed"),
        description: errorMessage,
        color: "danger",
      });
    } finally {
      // Dismiss Loading
      setIsAnalyzing(false);
    }
  };

  const handleSuccessDialogConfirm = () => {
    // Dismiss Loading (already done)
    // Redirect to Job Detail
    setShowSuccessDialog(false);
    router.push(`/jobs/${jobId}/generations/${generationId}/v3`);
  };

  // Show loading while checking generation status
  if (checkingGenerationStatus) {
    return (
      <div className="p-6">
        <div className="flex justify-center items-center py-8">
          <div className="text-text-grey">{tCommon("loading")}...</div>
        </div>
      </div>
    );
  }

  return (
    <>
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading
                  icon={<JobFillIcon className="text-main-primary" />}
                  title={t("title")}
                />
                <Breadcrumb crumbs={breadcrumbItems} />
              </div>
            </div>
          </div>
          <Card className="mb-8">
            <CardHeader>
              <h2 className="text-xl font-semibold text-gray-800">
                {t("extractionOverview")}
              </h2>
            </CardHeader>
            <CardBody className="p-8">
              <div className="space-y-6">
                <div className="flex items-center">
                  <span className="text-gray-600 font-medium w-32">
                    {t("jobName")}:
                  </span>
                  <span className="font-medium text-gray-800">
                    {job?.name || jobId}
                  </span>
                </div>

                <div className="flex items-center">
                  <span className="text-gray-600 font-medium w-32">
                    {t("extractionDate")}:
                  </span>
                  <span className="text-gray-800">
                    {formatDate(summaryData?.extraction_date)}
                  </span>
                </div>

                <div>
                  <div className="flex items-center mb-3">
                    <span className="text-gray-600 font-medium w-32">
                      {t("sourceFiles")}:
                    </span>
                  </div>
                  <div className="ml-32">
                    {loadingFiles ? (
                      <div className="text-gray-500 text-sm">
                        {tCommon("loading")}...
                      </div>
                    ) : attachedFiles.length > 0 ? (
                      <div className="space-y-3">
                        {Object.entries(groupFilesByType(attachedFiles)).map(
                          ([type, files]) => {
                            if (files.length === 0) return null;

                            const displayFiles = showAllFiles
                              ? files
                              : files.slice(0, 5);

                            return (
                              <div key={type}>
                                <div className="font-medium text-gray-700 mb-1">
                                  {getDiagramTypeLabel(type)} ({files.length}
                                  {t("fileCount")})
                                </div>
                                <div className="ml-4 space-y-1">
                                  {displayFiles.map((file, index) => (
                                    <div
                                      key={index}
                                      className="text-sm text-gray-600"
                                    >
                                      • {file.fileName}
                                    </div>
                                  ))}
                                </div>
                              </div>
                            );
                          },
                        )}

                        {Object.values(groupFilesByType(attachedFiles)).some(
                          (files) => files.length > 5,
                        ) && (
                          <div className="mt-3">
                            {!showAllFiles ? (
                              <button
                                className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                onClick={() => setShowAllFiles(true)}
                              >
                                {t("showAll")}
                              </button>
                            ) : (
                              <button
                                className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                onClick={() => setShowAllFiles(false)}
                              >
                                {t("close")}
                              </button>
                            )}
                          </div>
                        )}
                      </div>
                    ) : (
                      <div className="text-gray-500 text-sm">
                        {t("noFiles")}
                      </div>
                    )}
                  </div>
                </div>

                <div>
                  <div className="flex items-center mb-3">
                    <span className="text-gray-600 font-medium w-32">
                      {t("buildings")}:
                    </span>
                  </div>
                  <div className="ml-32">
                    {summaryData?.buildings &&
                    summaryData.buildings.length > 0 ? (
                      <div className="space-y-1">
                        {summaryData.buildings.map((building, index) => (
                          <div key={index} className="text-sm text-gray-600">
                            • {building}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="text-gray-500 text-sm">
                        {t("noBuildings")}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </CardBody>
          </Card>

          <div className="flex justify-center">
            <PrimaryButton
              className="px-12 py-3"
              color="primary"
              disabled={isAnalyzing}
              onClick={handleStartAnalyzing}
            >
              {isAnalyzing ? t("button.analyzing") : t("button.startAnalyzing")}
            </PrimaryButton>
          </div>
        </div>
      </div>

      {/* Full Screen Loading */}
      <LoadingScreen
        description={t("loading.description")}
        isOpen={isAnalyzing}
        title={t("loading.title")}
      />

      {/* Success Confirmation Dialog */}
      <ConfirmDialog
        confirmText={t("dialog.success.okButton")}
        isOpen={showSuccessDialog}
        message={t("dialog.success.message")}
        title={t("dialog.success.title")}
        type="success"
        onClose={handleSuccessDialogConfirm}
        onConfirm={handleSuccessDialogConfirm}
      />
    </>
  );
}

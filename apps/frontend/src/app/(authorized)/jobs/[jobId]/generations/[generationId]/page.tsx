"use client";

import { useParams, useRouter } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import { useAuth } from "@/app/auth-context";
import {
  DrawingIcon,
  TableIcon,
  FloorPlanIcon,
  RoomIcon,
  EquipmentIcon,
  FileIcon,
  SetupIcon,
} from "@/components/icons";
import { StatusCard } from "@/components/common/status-card";
import { PrimaryButton } from "@/components/common/button";
import { Heading } from "@/components/common/heading";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { jobService } from "@/lib/services/job-service";
import { JobDetailedResponseType, GenerationStatus } from "@/types/job-types";
import { BuildingSimpleResponseType } from "@/types/building-types";
import { StatusLabel } from "@/components/common/status-label";
import LoadingIndicator from "@/components/common/loading-indicator";
import JobSetupModal from "@/components/modals/edit/JobSetupModal";

const JobDetailCard: React.FC<{
  job: JobDetailedResponseType | null;
  generationStatus: GenerationStatus;
  jobId: string;
  generationId: string;
  onSetupClick: () => void;
  isAdmin: boolean;
}> = ({
  generationId,
  generationStatus,
  isAdmin,
  job,
  jobId,
  onSetupClick,
}) => {
  const { t } = useTranslation("jobs");
  const router = useRouter();
  const { user, isAdmin: checkIsAdmin, isManager, isEditor } = useAuth();

  if (!job) {
    return null;
  }

  const {
    name,
    jobCode,
    jvmClientCode,
    clientName,
    buildings,
    pjcUsers,
    jobPjcUsers,
    staffUsers,
  } = job;

  const handlePreview = () => {
    // TODO: Implement preview functionality
  };

  const handleDownloadSummary = () => {
    router.push(`/jobs/${jobId}/generations/${generationId}/summary`);
  };

  const getGenerationStatusType = (
    status: GenerationStatus,
  ): "error" | "complete" | "processing" | "text-only" => {
    switch (status) {
      case "success":
        return "complete";
      case "running":
        return "processing";
      case "fail":
        return "error";
      case "not_generated":
        return "text-only";
      default:
        return "text-only";
    }
  };

  const detailItems = [
    { label: t("jobs:detail.card.name"), value: name },
    {
      label: t("jobs:detail.card.jobCode"),
      value: jobCode || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.jvmClientCode"),
      value: jvmClientCode || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.clientName"),
      value: clientName || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.relatedBuildings"),
      value:
        (buildings || [])
          .map(
            (building: BuildingSimpleResponseType) =>
              building.name || `Building ${building.id.slice(0, 8)}`,
          )
          .join(", ") || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.generationStatus"),
      value: (
        <StatusLabel
          text={t(`jobs:generationStatus.${generationStatus}`)}
          type={getGenerationStatusType(generationStatus)}
        />
      ),
    },
    {
      label: t("jobs:detail.card.pjc"),
      value: (pjcUsers || []).join(", ") || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.jobPjc"),
      value:
        (jobPjcUsers || []).join(", ") || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.staff"),
      value:
        (staffUsers || []).length > 0 ? (staffUsers || []).join(", ") : "N/A",
    },
  ];

  // Setup button visibility logic based on user role and job-user relation type
  const shouldShowSetupButton = () => {
    if (!user) return false;

    // ADMINISTRATOR: hide setup button
    if (checkIsAdmin()) return false;

    // MANAGER with PJC relation: show setup button
    if (isManager() && job?.currentUserRelationType === "PJC") return true;

    // EDITOR with JOB_PJC relation AND isJobPjc flag: show setup button
    if (
      isEditor() &&
      job?.currentUserRelationType === "JOB_PJC" &&
      job?.isJobPjc === true
    )
      return true;

    // EDITOR with STAFF relation: hide setup button
    if (isEditor() && job?.currentUserRelationType === "STAFF") return false;

    // Default: hide setup button
    return false;
  };

  const canSetup = shouldShowSetupButton();

  return (
    <div className="bg-white p-6 rounded-lg w-full mb-8">
      <div className="flex justify-between items-start mb-4">
        <h2 className="flex-1">
          <Heading title={t("detail.card.title")} />
        </h2>
        {canSetup && (
          <button
            className="group flex items-center gap-2 px-4 py-2 border-2 border-main-primary bg-main-primary text-white rounded-lg hover:bg-white hover:text-main-primary transition-colors duration-200 font-medium"
            onClick={onSetupClick}
          >
            <SetupIcon className="w-5 h-5 transition-colors duration-200" />
            {t("detail.card.setupButton")}
          </button>
        )}
      </div>
      <div className="border-b mb-4" />
      <div className="flex flex-col p-4 mt-4">
        <div className="space-y-4 mb-6">
          {detailItems.map((item) => (
            <div key={item.label} className="flex items-center">
              <p className="w-48 text-body-m text-text-grey">{item.label}</p>
              <div className="text-body-m-bold text-text-black">
                {item.value}
              </div>
            </div>
          ))}
        </div>

        <div className="flex justify-end space-x-3">
          {/* Preview button - hidden as requested */}
          {false && (
            <PrimaryButton
              className="whitespace-nowrap"
              onClick={handlePreview}
            >
              {t("detail.card.previewButton")}
            </PrimaryButton>
          )}
          {/* Hide download summary button for admin users */}
          {!isAdmin && (
            <PrimaryButton
              className={`px-8 ${generationStatus !== "success" ? "cursor-not-allowed" : ""}`}
              disabled={generationStatus !== "success"}
              onClick={handleDownloadSummary}
            >
              {t("detail.card.downloadSummaryButton")}
            </PrimaryButton>
          )}
        </div>
      </div>
    </div>
  );
};

export default function JobDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { t } = useTranslation();
  const { isAdmin } = useAuth();
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const [job, setJob] = useState<JobDetailedResponseType | null>(null);
  const [generationStatus, setGenerationStatus] =
    useState<GenerationStatus>("not_generated");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isSetupModalOpen, setIsSetupModalOpen] = useState(false);

  useEffect(() => {
    if (jobId) {
      setLoading(true);
      setError(null);
      // Fetch job details and generation status in parallel
      Promise.all([
        jobService.getJob(jobId),
        jobService.getJobGenerationStatus(jobId),
      ])
        .then(([jobData, statusData]) => {
          setJob(jobData);
          setGenerationStatus(statusData.status);
        })
        .catch((err) => {
          console.error("Failed to fetch job data", err);
          setError(err.message || t("jobs:detail.page.loadError"));
          // Set default status on error
          setGenerationStatus("not_generated");
        })
        .finally(() => {
          setLoading(false);
        });
    }
  }, [jobId]);

  const breadcrumbItems = [
    { title: t("jobs:detail.page.breadcrumbBase"), path: "/" },
    {
      title: job?.name || t("jobs:detail.page.loadingJob"),
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
  ];

  const getMasterIconColor = (status: GenerationStatus) => {
    return status === "success" ? "text-main-primary" : "text-text-grey";
  };

  const isMasterClickable = (status: GenerationStatus) => {
    return status === "success";
  };

  const masterStatusData = [
    {
      title: t("jobs:detail.masterStatus.drawingMaster.title"),
      statusType: "text-only" as const,
      statusText: "", // Remove status text as requested
      icon: <DrawingIcon className={getMasterIconColor(generationStatus)} />,
      path: `/jobs/${jobId}/generations/${generationId}/drawing`,
      clickable: isMasterClickable(generationStatus),
    },
    {
      title: t("jobs:detail.masterStatus.figureMaster.title"),
      statusType: "text-only" as const,
      statusText: "", // Remove status text as requested
      icon: <TableIcon className={getMasterIconColor(generationStatus)} />,
      path: `/jobs/${jobId}/generations/${generationId}/table-figure`,
      clickable: isMasterClickable(generationStatus),
    },
    {
      title: t("jobs:detail.masterStatus.floorMaster.title"),
      statusType: "text-only" as const,
      statusText: "", // Remove status text as requested
      icon: <FloorPlanIcon className={getMasterIconColor(generationStatus)} />,
      path: `/jobs/${jobId}/generations/${generationId}/floor`,
      clickable: isMasterClickable(generationStatus),
    },
    {
      title: t("jobs:detail.masterStatus.roomMaster.title"),
      statusType: "text-only" as const,
      statusText: "", // Remove status text as requested
      icon: <RoomIcon className={getMasterIconColor(generationStatus)} />,
      path: `/jobs/${jobId}/generations/${generationId}/room`,
      clickable: isMasterClickable(generationStatus),
    },
    {
      title: t("jobs:detail.masterStatus.equipmentMaster.title"),
      statusType: "text-only" as const,
      statusText: "", // Remove status text as requested
      icon: <EquipmentIcon className={getMasterIconColor(generationStatus)} />,
      path: `/jobs/${jobId}/generations/${generationId}/equipments`,
      clickable: isMasterClickable(generationStatus),
    },
  ];

  const handleMasterCardClick = (master: (typeof masterStatusData)[0]) => {
    if (master.clickable) {
      router.push(master.path);
    }
  };

  const handleSetupClick = () => {
    setIsSetupModalOpen(true);
  };

  const handleSetupModalClose = () => {
    setIsSetupModalOpen(false);
  };

  // Check if file manage button should be enabled
  // const isFileManageEnabled = generationStatus === "not_generated";

  // Loading state
  if (loading) {
    return (
      <div className="p-6">
        <div className="flex justify-center items-center py-20">
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500">{t("common:loading")}</div>
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div className="p-6">
        <div className="flex flex-col items-center justify-center py-20 space-y-4">
          <div className="text-danger text-center">
            <h2 className="text-xl font-semibold">{t("common:error")}</h2>
            <p className="text-sm mt-2">{error}</p>
          </div>
          <PrimaryButton onClick={() => window.location.reload()}>
            {t("common:retry")}
          </PrimaryButton>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <div className="h-full w-full">
        <div className="flex flex-col h-full">
          <div className="flex justify-between items-center mb-6">
            <div className="flex flex-col gap-y-2">
              <Heading
                icon={<FileIcon className="text-main-primary" />}
                title={t("jobs:detail.page.title")}
              />
              <Breadcrumb crumbs={breadcrumbItems} />
            </div>
            {/* Hide file management button for admin users */}
            {!isAdmin() && (
              <PrimaryButton
                disabled={
                  generationStatus === "running" ||
                  generationStatus === "success"
                }
                onClick={() => {
                  router.push(
                    `/jobs/${jobId}/generations/${generationId}/files`,
                  );
                }}
              >
                {t("jobs:detail.page.addFilesButton")}
              </PrimaryButton>
            )}
          </div>

          <JobDetailCard
            generationId={generationId}
            generationStatus={generationStatus}
            isAdmin={isAdmin()}
            job={job}
            jobId={jobId}
            onSetupClick={handleSetupClick}
          />

          {/* Hide master cards section for admin users */}
          {!isAdmin() && (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 lg:gap-6">
              {masterStatusData.map((master, index) => (
                <StatusCard
                  key={index}
                  className={
                    !master.clickable ? "cursor-not-allowed opacity-75" : ""
                  }
                  icon={master.icon}
                  statusText={master.statusText}
                  statusType={master.statusType}
                  title={master.title}
                  onClick={
                    master.clickable
                      ? () => handleMasterCardClick(master)
                      : undefined
                  }
                />
              ))}
            </div>
          )}
        </div>
      </div>

      <JobSetupModal
        isOpen={isSetupModalOpen}
        job={job}
        onClose={handleSetupModalClose}
        onSuccess={() => {
          // Refresh job data after successful setup
          if (jobId) {
            jobService.getJob(jobId).then(setJob);
          }
        }}
      />
    </div>
  );
}

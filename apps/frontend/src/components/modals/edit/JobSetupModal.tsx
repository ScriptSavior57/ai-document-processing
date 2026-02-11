"use client";

import type {
  JobDetailedResponseType,
  JobSetupRequestType,
} from "@/types/job-types";
import type { BuildingResponseType } from "@/types/building-types";
import type { UserResponseType } from "@/types/user-types";

import React, { useState, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { useAuth } from "@/app/auth-context";
import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { ListAltAddIcon } from "@/components/icons";
import { CustomMultiSelect } from "@/components/common/custom-heroui";
import { Heading } from "@/components/common/heading";
import { buildingService } from "@/lib/services/building-service";
import { userService } from "@/lib/services/user-service";
import { jobService } from "@/lib/services/job-service";

interface JobSetupModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  job: JobDetailedResponseType | null;
}

export default function JobSetupModal({
  isOpen,
  onClose,
  onSuccess,
  job,
}: JobSetupModalProps) {
  const { t } = useTranslation("jobs");
  const { t: tCommon } = useTranslation("common");
  const { isManager, isEditor } = useAuth();

  const [isLoading, setIsLoading] = useState(false);
  const [formData, setFormData] = useState<JobSetupRequestType>({
    buildingIds: [],
    jobPjcUserIds: [],
    userIds: [],
  });
  const [buildings, setBuildings] = useState<BuildingResponseType[]>([]);
  const [users, setUsers] = useState<UserResponseType[]>([]);
  const [loadingBuildings, setLoadingBuildings] = useState(false);
  const [loadingUsers, setLoadingUsers] = useState(false);

  // Determine what fields to show based on user role and relation type
  const isManagerWithPjc =
    isManager() && job?.currentUserRelationType === "PJC";
  const isEditorWithJobPjc =
    isEditor() &&
    job?.currentUserRelationType === "JOB_PJC" &&
    job?.isJobPjc === true;

  // Helper functions for user filtering
  const getJobPjcCandidates = (): UserResponseType[] => {
    if (!users || !job) return [];

    // Get current job's PJC user IDs (to exclude)
    const currentJobPjcUserIds = job.pjcUserIds || [];

    // Get currently selected staff user IDs (to exclude)
    const selectedStaffUserIds = formData.userIds || [];

    // Filter: All users EXCEPT current job's PJC users AND currently selected staff
    return users.filter(
      (user) =>
        !currentJobPjcUserIds.includes(user.id) &&
        !selectedStaffUserIds.includes(user.id),
    );
  };

  const getStaffCandidates = (): UserResponseType[] => {
    if (!users || !job) return [];

    // Get current job's PJC user IDs (to exclude)
    const currentJobPjcUserIds = job.pjcUserIds || [];

    // Get current job's JOB_PJC user IDs (to exclude for Job PJC role)
    const currentJobPjcUsers = job.jobPjcUserIds || [];

    // Get currently selected job_pjc user IDs (to exclude)
    const selectedJobPjcUserIds = formData.jobPjcUserIds || [];

    let excludedUserIds = [...currentJobPjcUserIds, ...selectedJobPjcUserIds];

    // For Job PJC role, also exclude current job's JOB_PJC users
    if (isEditorWithJobPjc) {
      excludedUserIds = [...excludedUserIds, ...currentJobPjcUsers];
    }

    // Filter: All users EXCEPT excluded users
    return users.filter((user) => !excludedUserIds.includes(user.id));
  };

  // Selection handlers that trigger re-renders for dynamic list updates
  const handleJobPjcSelection = (selectedIds: string[]) => {
    setFormData({ ...formData, jobPjcUserIds: selectedIds });
  };

  const handleStaffSelection = (selectedIds: string[]) => {
    setFormData({ ...formData, userIds: selectedIds });
  };

  useEffect(() => {
    const fetchData = async () => {
      if (!isOpen || !job) return;

      // Fetch buildings
      setLoadingBuildings(true);

      try {
        const buildingData = await buildingService.getBuildings(
          1,
          1000,
          true,
          false,
        );

        setBuildings(buildingData.items || []);
      } catch (error) {
        console.error("Error loading buildings:", error);
        addToast({
          timeout: 4000,
          title: tCommon("error"),
          description: tCommon("failedToLoadBuildings"),
          color: "danger",
        });
      } finally {
        setLoadingBuildings(false);
      }

      // Fetch users - only EDITOR users for JOB-specific PJC or staff selection
      setLoadingUsers(true);

      try {
        // For Manager Login, when selecting staff for job setup, only show EDITOR users
        const userData = await userService.getUsersByRoles(1, 1000, ["EDITOR"]);

        setUsers(userData.items || []);
      } catch (error) {
        console.error("Error loading users:", error);
        addToast({
          timeout: 4000,
          title: tCommon("error"),
          description: tCommon("failedToLoadUsers"),
          color: "danger",
        });
      } finally {
        setLoadingUsers(false);
      }

      // Set current values
      setFormData({
        buildingIds: job.buildings?.map((b) => b.id) || [],
        jobPjcUserIds: job.jobPjcUserIds || [],
        userIds: job.staffUserIds || [],
      });
    };

    fetchData();
  }, [job, isOpen]);

  const resetForm = () => {
    if (job) {
      setFormData({
        buildingIds: job.buildings?.map((b) => b.id) || [],
        jobPjcUserIds: job.jobPjcUserIds || [],
        userIds: job.staffUserIds || [],
      });
    } else {
      setFormData({
        buildingIds: [],
        jobPjcUserIds: [],
        userIds: [],
      });
    }
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!job) return;

    setIsLoading(true);

    try {
      await jobService.setupJob(job.id, formData);

      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("setupSuccess"),
        color: "success",
      });

      onSuccess?.();
      onClose();
    } catch (error: any) {
      let errorMessage = t("setupFailed");

      if (error.response?.status === 400) {
        errorMessage =
          error.response.data?.messages?.[0]?.message || tCommon("badRequest");
      } else if (error.response?.status === 403) {
        errorMessage = tCommon("forbidden");
      } else if (error.response?.status === 404) {
        errorMessage = t("jobNotFound");
      } else if (error.response?.status === 500) {
        errorMessage = tCommon("serverError");
      }

      addToast({
        timeout: 4000,
        title: tCommon("error"),
        description: errorMessage,
        color: "danger",
      });
    } finally {
      setIsLoading(false);
    }
  };

  if (!job) return null;

  // MANAGER can see all fields (buildings, job-pjc, staff)
  // JOB_PJC can see buildings and staff fields
  const showBuildingsField = isManagerWithPjc || isEditorWithJobPjc;
  const showJobPjcField = isManagerWithPjc;
  const showStaffField = isManagerWithPjc || isEditorWithJobPjc;

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("detail.card.setupButton")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          {showBuildingsField && (
            <CustomMultiSelect
              className="w-full"
              label={tCommon("buildings")}
              options={buildings.map((b) => ({
                key: b.id,
                label: b.name || `${t("buildingLabel")} ${b.id.slice(0, 8)}`,
                value: b.id,
              }))}
              placeholder={
                loadingBuildings ? tCommon("loading") : t("selectBuildings")
              }
              value={formData.buildingIds}
              onSelectionChange={(selectedIds) => {
                setFormData({ ...formData, buildingIds: selectedIds });
              }}
            />
          )}

          {showJobPjcField && (
            <CustomMultiSelect
              className="w-full"
              label={t("jobPjc")}
              options={getJobPjcCandidates().map((u) => ({
                key: u.id,
                label:
                  `${u.firstName || ""} ${u.lastName || ""}`.trim() ||
                  u.emailAddress ||
                  `${t("userDefault")} ${u.id.slice(0, 8)}`,
                value: u.id,
              }))}
              placeholder={
                loadingUsers ? tCommon("loading") : t("selectJobPjc")
              }
              value={formData.jobPjcUserIds}
              onSelectionChange={handleJobPjcSelection}
            />
          )}

          {showStaffField && (
            <CustomMultiSelect
              className="w-full"
              label={tCommon("staff")}
              options={getStaffCandidates().map((u) => ({
                key: u.id,
                label:
                  `${u.firstName || ""} ${u.lastName || ""}`.trim() ||
                  u.emailAddress ||
                  `${t("userDefault")} ${u.id.slice(0, 8)}`,
                value: u.id,
              }))}
              placeholder={loadingUsers ? tCommon("loading") : t("selectStaff")}
              value={formData.userIds}
              onSelectionChange={handleStaffSelection}
            />
          )}
        </div>

        <div className="flex justify-end items-center gap-2 mt-6">
          <TertiaryButton
            className="px-8"
            disabled={isLoading}
            type="button"
            onClick={handleClose}
          >
            {tCommon("cancel")}
          </TertiaryButton>
          <PrimaryButton className="px-8" disabled={isLoading} type="submit">
            {tCommon("save")}
          </PrimaryButton>
        </div>
      </form>
    </EditModal>
  );
}

"use client";

import type { UserResponseType } from "@/types/user-types";

import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import { JobFillIcon } from "@/components/icons";
import { TertiaryButton, PrimaryButton } from "@/components/common/button";
import { JobUpdateRequestType } from "@/types/job-types";
import { jobService } from "@/lib/services/job-service";
import EditModal from "@/components/common/edit-modal";
import { Heading } from "@/components/common/heading";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { CustomTextarea } from "@/components/common/custom-heroui/custom-textarea";
import { CustomSelect } from "@/components/common/custom-heroui";
import { userService } from "@/lib/services/user-service";
import LoadingIndicator from "@/components/common/loading-indicator";

interface JobEditModalProps {
  open: boolean;
  jobId: string | null;
  onClose: () => void;
  onSubmit: (data: JobUpdateRequestType) => void;
}

export default function JobEditModal({
  open,
  jobId,
  onClose,
  onSubmit,
}: JobEditModalProps) {
  const { t } = useTranslation(["common", "jobs"]);
  const [users, setUsers] = useState<
    Pick<UserResponseType, "id" | "firstName" | "lastName" | "emailAddress">[]
  >([]);
  const [loadingUsers, setLoadingUsers] = useState(false);
  const [loadingJob, setLoadingJob] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [formData, setFormData] = useState<JobUpdateRequestType>({
    name: "",
    description: "",
    yearBuilt: 2025,
    jvmClientCode: "",
    clientName: "",
    jobCode: "",
    pjcUserId: "",
  });

  useEffect(() => {
    const fetchData = async () => {
      if (!open || !jobId) return;

      setLoadingUsers(true);
      setLoadingJob(true);

      try {
        // Fetch users and job data in parallel
        const [userData, jobResponse] = await Promise.all([
          userService.getUsersByRoles(1, 1000, ["EDITOR"]), // Only MANAGER users for PJC selection
          jobService.getJob(jobId),
        ]);

        // add PJC user IDs to the users because PJC user is Manager
        const _users = (userData.items || []).map((user) => ({
          id: user.id,
          firstName: user.firstName,
          lastName: user.lastName,
          emailAddress: user.emailAddress,
        }));

        if (
          jobResponse.pjcUserIds &&
          jobResponse.pjcUserIds.length > 0 &&
          jobResponse.pjcUsers &&
          jobResponse.pjcUsers.length > 0
        ) {
          const [pjcFirstName, pjcLastName] =
            jobResponse.pjcUsers[0].split(" ");

          _users.push({
            id: jobResponse.pjcUserIds[0],
            firstName: pjcFirstName,
            lastName: pjcLastName,
            emailAddress: "MANAGER",
          });
        }
        setUsers(_users);

        // Extract PJC user ID from job data if available
        const pjcUserId =
          jobResponse?.pjcUserIds && jobResponse.pjcUserIds.length > 0
            ? jobResponse.pjcUserIds[0]
            : "";

        setFormData({
          name: jobResponse?.name || "",
          description: jobResponse?.description || "",
          yearBuilt: jobResponse?.yearBuilt || 2025,
          jvmClientCode: jobResponse?.jvmClientCode || "",
          clientName: jobResponse?.clientName || "",
          jobCode: jobResponse?.jobCode || "",
          pjcUserId: pjcUserId,
        });
      } catch (error) {
        console.error("Error loading data:", error);
      } finally {
        setLoadingUsers(false);
        setLoadingJob(false);
      }
    };

    if (open && jobId) {
      fetchData();
    }
  }, [open, jobId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isSubmitting) {
      setIsSubmitting(true);
      try {
        // Set construction year to fixed value 2025
        await onSubmit({
          ...formData,
          yearBuilt: 2025,
          description: formData.description || "", // Backend now handles empty string properly
        });
      } finally {
        setIsSubmitting(false);
      }
    }
  };

  return (
    <EditModal open={open} onClose={onClose}>
      <Heading
        className="text-main-primary"
        icon={<JobFillIcon className="text-main-primary" size={24} />}
        title={t("updateJobInfo", { ns: "common" })}
      />
      {(isSubmitting || loadingJob) && (
        <div className="absolute inset-0 bg-white/80 flex items-center justify-center z-50 rounded-lg">
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500 text-lg font-medium">
              {isSubmitting
                ? t("saving", { ns: "common" })
                : t("loading", { ns: "common" })}
              ...
            </div>
          </div>
        </div>
      )}
      <form onSubmit={handleSubmit}>
        <div className="space-y-4 py-4">
          <CustomInput
            required
            label={t("jvmClientCode", { ns: "jobs" })}
            placeholder=""
            value={formData.jvmClientCode || ""}
            onChange={(e) =>
              setFormData({ ...formData, jvmClientCode: e.target.value })
            }
          />

          <CustomInput
            required
            label={t("clientName", { ns: "jobs" })}
            placeholder=""
            value={formData.clientName || ""}
            onChange={(e) =>
              setFormData({ ...formData, clientName: e.target.value })
            }
          />

          <CustomInput
            required
            label={t("jobCodeLabel", { ns: "jobs" })}
            placeholder={t("jobCodePlaceholder", { ns: "jobs" })}
            value={formData.jobCode || ""}
            onChange={(e) => {
              const value = e.target.value;

              if (
                value === "" ||
                (value.startsWith("z") && /^z[a-zA-Z0-9]*$/.test(value))
              ) {
                setFormData({ ...formData, jobCode: value });
              }
            }}
          />

          <CustomInput
            required
            label={t("nameLabel", { ns: "jobs" })}
            placeholder={t("enterJobName", { ns: "common" })}
            value={formData.name || ""}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          />

          <CustomSelect
            required
            label={t("pjcLabel", { ns: "jobs" })}
            options={users.map((u) => ({
              key: u.id,
              label:
                `${u.firstName || ""} ${u.lastName || ""}`.trim() ||
                u.emailAddress ||
                `${t("userDefault", { ns: "jobs" })} ${u.id.slice(0, 8)}`,
              value: u.id,
            }))}
            placeholder={
              loadingUsers
                ? t("loadingUsers", { ns: "jobs" })
                : t("selectPjcUser", { ns: "jobs" })
            }
            value={formData.pjcUserId || ""}
            onSelectionChange={(value) =>
              setFormData({ ...formData, pjcUserId: value })
            }
          />

          <CustomTextarea
            label={t("notes", { ns: "common" })}
            placeholder={t("enterNotes", { ns: "common" })}
            rows={3}
            value={formData.description || ""}
            onChange={(e) =>
              setFormData({ ...formData, description: e.target.value })
            }
          />
        </div>
        <div className="flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isSubmitting} type="submit">
            {t("edit", { ns: "common" })}
          </PrimaryButton>
          <TertiaryButton
            disabled={isSubmitting}
            type="button"
            onClick={onClose}
          >
            {t("cancel", { ns: "common" })}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

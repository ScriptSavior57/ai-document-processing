"use client";

import type { UserResponseType } from "@/types/user-types";

import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import { JobFillIcon } from "@/components/icons";
import { TertiaryButton, PrimaryButton } from "@/components/common/button";
import { JobCreateRequestType } from "@/types/job-types";
import EditModal from "@/components/common/edit-modal";
import { Heading } from "@/components/common/heading";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { CustomTextarea } from "@/components/common/custom-heroui/custom-textarea";
import { CustomSelect } from "@/components/common/custom-heroui";
import { userService } from "@/lib/services/user-service";
import LoadingIndicator from "@/components/common/loading-indicator";

interface JobCreateModalProps {
  open: boolean;
  onClose: () => void;
  onSubmit: (data: JobCreateRequestType) => void;
}

export default function JobCreateModal({
  open,
  onClose,
  onSubmit,
}: JobCreateModalProps) {
  const { t } = useTranslation(["common", "jobs"]);
  const [users, setUsers] = useState<UserResponseType[]>([]);
  const [loadingUsers, setLoadingUsers] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [formData, setFormData] = useState<JobCreateRequestType>({
    name: "",
    description: "",
    yearBuilt: 2025,
    jvmClientCode: "",
    clientName: "",
    jobCode: "",
    pjcUserId: "",
  });

  useEffect(() => {
    const fetchUsers = async () => {
      if (!open) return;

      setLoadingUsers(true);
      try {
        const userData = await userService.getUsersByRoles(1, 1000, ["EDITOR"]); // Only MANAGER users for PJC selection

        setUsers(userData.items || []);
      } catch (error) {
        console.error("Error loading users:", error);
      } finally {
        setLoadingUsers(false);
      }
    };

    if (open) {
      setFormData({
        name: "",
        description: "",
        yearBuilt: 2025,
        jvmClientCode: "",
        clientName: "",
        jobCode: "",
        pjcUserId: "",
      });
      fetchUsers();
    }
  }, [open]);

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

  const handleClose = () => {
    setFormData({
      name: "",
      description: "",
      yearBuilt: 2025,
      jvmClientCode: "",
      clientName: "",
      jobCode: "",
      pjcUserId: "",
    });
    onClose();
  };

  return (
    <EditModal open={open} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={<JobFillIcon className="text-main-primary" />}
        title={t("createNewJob", { ns: "common" })}
      />
      {isSubmitting && (
        <div className="absolute inset-0 bg-white/80 flex items-center justify-center z-50 rounded-lg">
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500 text-lg font-medium">
              {t("loading", { ns: "common" })}...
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
            placeholder=""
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
            value={formData.pjcUserId}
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
            {t("createButton", { ns: "common" })}
          </PrimaryButton>
          <TertiaryButton
            disabled={isSubmitting}
            type="button"
            onClick={handleClose}
          >
            {t("cancel", { ns: "common" })}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

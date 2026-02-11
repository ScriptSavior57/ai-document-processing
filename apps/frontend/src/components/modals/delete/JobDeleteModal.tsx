"use client";

import React, { useState } from "react";
import { useTranslation } from "react-i18next";
import {
  Modal,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalFooter,
  addToast,
} from "@heroui/react";

import { WarningFillIcon } from "@/components/icons";
import { TertiaryButton, DangerDeleteButton } from "@/components/common/button";
import { jobService } from "@/lib/services/job-service";

interface JobDeleteModalProps {
  open: boolean;
  onClose: () => void;
  onConfirm: () => void;
  job?: { id: string; name?: string };
}

export default function JobDeleteModal({
  open,
  onClose,
  onConfirm,
  job,
}: JobDeleteModalProps) {
  const { t } = useTranslation(["common", "jobs"]);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleConfirmDelete = async () => {
    if (!job) return;

    setIsDeleting(true);

    try {
      await jobService.deleteJob(job.id);
      addToast({
        color: "success",
        title: t("success", { ns: "common" }),
        description: t("deleteSuccess", { ns: "common" }),
      });
      onConfirm();
    } catch (error) {
      console.error("Failed to delete job:", error);
      addToast({
        color: "danger",
        title: t("error", { ns: "common" }),
        description: t("deleteFailed", { ns: "common" }),
      });
    } finally {
      setIsDeleting(false);
      onClose();
    }
  };

  const handleClose = () => {
    if (!isDeleting) {
      onClose();
    }
  };

  return (
    <Modal isOpen={open} placement="center" size="md" onClose={handleClose}>
      <ModalContent>
        <>
          <ModalHeader className="flex items-center justify-start gap-1 text-[#FF3B30]">
            <WarningFillIcon size={36} />
            {t("deleteJobConfirmation", { ns: "common" })}
          </ModalHeader>
          <ModalBody>
            <p className="text-sm md:text-base">
              {t("deleteJobMessage", { ns: "common" })}
            </p>
          </ModalBody>
          <ModalFooter>
            <div className="flex flex-row gap-2 w-full justify-end">
              <DangerDeleteButton
                disabled={isDeleting}
                onClick={handleConfirmDelete}
              >
                {isDeleting
                  ? t("deleting", { ns: "common" })
                  : t("deleteButton", { ns: "common" })}
              </DangerDeleteButton>
              <TertiaryButton disabled={isDeleting} onClick={handleClose}>
                {t("cancel", { ns: "common" })}
              </TertiaryButton>
            </div>
          </ModalFooter>
        </>
      </ModalContent>
    </Modal>
  );
}

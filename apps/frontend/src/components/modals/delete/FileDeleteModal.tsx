"use client";

import React, { useState } from "react";
import {
  Modal,
  ModalContent,
  ModalHeader,
  ModalBody,
  addToast,
} from "@heroui/react";
import { useTranslation } from "react-i18next";

import { DangerDeleteButton, TertiaryButton } from "@/components/common/button";
import { fileService } from "@/lib/services/file-service";
import { WarningFillIcon } from "@/components/icons";
import { FileResponseType } from "@/types/file-types";

interface FileDeleteModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  file: FileResponseType | null;
}

export default function FileDeleteModal({
  isOpen,
  onClose,
  onSuccess,
  file,
}: FileDeleteModalProps) {
  const { t } = useTranslation("files");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);

  const handleDelete = async () => {
    if (!file || !file.id) return;

    setIsLoading(true);

    try {
      await fileService.deleteFile(file.id);

      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("deleteSuccess"),
        color: "success",
      });

      // Call onSuccess BEFORE closing to ensure file list refreshes
      onSuccess?.();
      onClose();
    } catch (error: any) {
      addToast({
        timeout: 4000,
        title: t("deleteFailed"),
        description: error.response?.data?.message || t("deleteFailed"),
        color: "danger",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Modal isOpen={isOpen} placement="center" size="sm" onClose={onClose}>
      <ModalContent>
        <ModalHeader className="flex items-center justify-start gap-3">
          <WarningFillIcon size={30} />
          <span className="text-danger">{t("modal.fileDelete")}</span>
        </ModalHeader>
        <ModalBody>
          <div className="pb-4">
            <p className="text-gray-700 mb-6">
              {t("modal.deleteConfirmation")}
            </p>

            <div className="flex justify-end gap-4">
              <TertiaryButton disabled={isLoading} onClick={onClose}>
                {tCommon("cancel")}
              </TertiaryButton>
              <DangerDeleteButton disabled={isLoading} onClick={handleDelete}>
                {t("modal.delete")}
              </DangerDeleteButton>
            </div>
          </div>
        </ModalBody>
      </ModalContent>
    </Modal>
  );
}

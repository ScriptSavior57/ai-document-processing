"use client";

import type { BuildingExpandResponseType } from "@/types/building-types";

import React, { useState } from "react";
import {
  Modal,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalFooter,
  addToast,
} from "@heroui/react";
import { useTranslation } from "react-i18next";

import { DangerDeleteButton, TertiaryButton } from "@/components/common/button";
import { buildingService } from "@/lib/services/building-service";
import { WarningFillIcon } from "@/components/icons";

interface BuildingDeleteModalProps {
  open: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  building: BuildingExpandResponseType | null;
}

export default function BuildingDeleteModal({
  open,
  onClose,
  onSuccess,
  building,
}: BuildingDeleteModalProps) {
  const { t } = useTranslation("buildings");
  const { t: tCommon } = useTranslation("common");

  const [isDeleting, setIsDeleting] = useState(false);

  const handleConfirmDelete = async () => {
    if (!building) return;

    setIsDeleting(true);

    try {
      await buildingService.softDeleteBuilding(building.id);

      addToast({
        timeout: 3000,
        title: tCommon("success"),
        description: t("buildingDeletedSuccessfully"),
        color: "success",
      });

      onClose();
      onSuccess?.();
    } catch (error: any) {
      let errorMessage = t("failedToDeleteBuilding");

      if (error.response?.status === 404) {
        errorMessage = t("buildingNotFound");
      } else if (error.response?.status === 403) {
        errorMessage = tCommon("permissionDenied");
      } else if (error.response?.status === 401) {
        errorMessage = tCommon("authenticationFailed");
      } else if (error.response?.status === 409) {
        errorMessage = t("cannotDeleteBuilding");
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      }

      addToast({
        timeout: 4000,
        title: tCommon("deleteFailed"),
        description: errorMessage,
        color: "danger",
      });
    } finally {
      setIsDeleting(false);
    }
  };

  const handleClose = () => {
    if (!isDeleting) {
      onClose();
    }
  };

  if (!building) return null;

  return (
    <Modal isOpen={open} placement="center" size="md" onClose={handleClose}>
      <ModalContent>
        {(_onClose) => (
          <>
            <ModalHeader className="flex items-center justify-start gap-1 text-[#FF3B30]">
              <WarningFillIcon size={36} />
              {t("buildingDeletion")}
            </ModalHeader>
            <ModalBody>
              <p className="text-sm md:text-base">
                {t("confirmDeleteSpecificBuilding", { name: building.name })}
              </p>
            </ModalBody>
            <ModalFooter>
              <div className="flex flex-row gap-2 w-full justify-end">
                <DangerDeleteButton
                  disabled={isDeleting}
                  onClick={handleConfirmDelete}
                >
                  {isDeleting ? tCommon("deleting") : t("deleteAction")}
                </DangerDeleteButton>

                <TertiaryButton disabled={isDeleting} onClick={handleClose}>
                  {tCommon("cancel")}
                </TertiaryButton>
              </div>
            </ModalFooter>
          </>
        )}
      </ModalContent>
    </Modal>
  );
}

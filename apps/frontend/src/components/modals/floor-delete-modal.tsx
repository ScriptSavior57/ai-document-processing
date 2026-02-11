"use client";

import { useTranslation } from "react-i18next";
import { AlertTriangle } from "lucide-react";

import EditModal from "../common/edit-modal";
import { DangerDeleteButton, TertiaryButton } from "../common/button";

import { FloorResponseType } from "@/types/floor-types";

type FloorDeleteModalProps = {
  open?: boolean;
  floor?: FloorResponseType;
  onClose: () => void;
  onConfirm: () => void;
};

export default function FloorDeleteModal({
  open,
  floor,
  onClose,
  onConfirm,
}: FloorDeleteModalProps) {
  const { t } = useTranslation("floors");
  const { t: tCommon } = useTranslation("common");

  const handleConfirm = () => {
    onConfirm();
    onClose();
  };

  return (
    <EditModal open={open} onClose={onClose}>
      <div className="flex items-center gap-3 mb-4">
        <AlertTriangle className="text-red-500" size={24} />
        <span className="text-lg font-semibold text-red-600">
          {t("floorDeletion")}
        </span>
      </div>

      <div className="mb-6">
        <p className="text-gray-700">
          {floor
            ? t("confirmDeleteSpecificFloor", {
                name: floor.name,
              })
            : t("confirmDeleteFloor")}
        </p>
      </div>

      <div className="w-full flex justify-end gap-4 mb-4">
        <DangerDeleteButton onClick={handleConfirm}>
          {t("deleteAction")}
        </DangerDeleteButton>
        <TertiaryButton onClick={onClose}>{tCommon("cancel")}</TertiaryButton>
      </div>
    </EditModal>
  );
}

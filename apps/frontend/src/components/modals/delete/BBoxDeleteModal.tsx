"use client";

import React from "react";
import { useTranslation } from "react-i18next";

import { DangerDeleteButton, TertiaryButton } from "@/components/common/button";
import { WarningFillIcon } from "@/components/icons";

interface BBoxDeleteModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  itemName?: string;
  itemType: "figure" | "equipment" | "room" | "floor";
  isDeleting?: boolean;
}

export default function BBoxDeleteModal({
  isOpen,
  onClose,
  onConfirm,
  itemName,
  itemType,
  isDeleting = false,
}: BBoxDeleteModalProps) {
  const { t } = useTranslation("common");

  if (!isOpen) return null;

  const getTypeLabel = () => {
    switch (itemType) {
      case "figure":
        return t("tableFigure");
      case "equipment":
        return t("equipment");
      case "room":
        return t("room");
      case "floor":
        return t("floor");
      default:
        return t("item");
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
        <div className="flex items-center mb-4">
          <WarningFillIcon className="w-6 h-6 text-warning mr-3" />
          <h3 className="text-lg font-semibold text-text-black">
            {t("deleteConfirmation")}
          </h3>
        </div>

        <div className="mb-6">
          <p className="text-text-grey mb-2">
            {t("deleteConfirmMessage", {
              type: getTypeLabel(),
              name: itemName || t("thisItem"),
            })}
          </p>
          <p className="text-sm text-text-grey">
            {t("deleteActionCannotBeUndone")}
          </p>
        </div>

        <div className="flex justify-end gap-3">
          <TertiaryButton disabled={isDeleting} onClick={onClose}>
            {t("cancel")}
          </TertiaryButton>
          <DangerDeleteButton
            disabled={isDeleting}
            // loading={isDeleting}
            onClick={onConfirm}
          >
            {t("delete")}
          </DangerDeleteButton>
        </div>
      </div>
    </div>
  );
}

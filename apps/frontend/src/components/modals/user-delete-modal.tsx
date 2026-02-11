"use client";

import { useTranslation } from "react-i18next";
import { AlertTriangle } from "lucide-react";

import EditModal from "../common/edit-modal";
import { DangerDeleteButton, TertiaryButton } from "../common/button";

import { UserResponseType } from "@/types/user-types";

type UserDeleteModalProps = {
  open?: boolean;
  user?: UserResponseType;
  onClose: () => void;
  onConfirm: () => void;
};

export default function UserDeleteModal({
  open,
  user,
  onClose,
  onConfirm,
}: UserDeleteModalProps) {
  const { t } = useTranslation("users");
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
          {t("userDeletion")}
        </span>
      </div>

      <div className="mb-6">
        <p className="text-gray-700">
          {user
            ? t("confirmDeleteSpecificUser", {
                firstName: user.firstName,
                lastName: user.lastName,
              })
            : t("confirmDeleteUser")}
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

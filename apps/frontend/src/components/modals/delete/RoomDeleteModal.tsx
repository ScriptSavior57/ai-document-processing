"use client";

import type { RoomResponseType } from "@/types/room-types";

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
import { roomService } from "@/lib/services/room-service";
import { WarningFillIcon } from "@/components/icons";

interface RoomDeleteModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  room: RoomResponseType | null;
}

export default function RoomDeleteModal({
  isOpen,
  onClose,
  onSuccess,
  room,
}: RoomDeleteModalProps) {
  const { t } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");

  const [isDeleting, setIsDeleting] = useState(false);

  const handleConfirmDelete = async () => {
    if (!room) return;

    setIsDeleting(true);

    try {
      await roomService.softDeleteRoom(room.id);

      addToast({
        timeout: 3000,
        title: tCommon("success"),
        description: t("deleteSuccess"),
        color: "success",
      });

      onClose();
      onSuccess?.();
    } catch (error: any) {
      let errorMessage = t("deleteFailed");

      if (error.response?.status === 404) {
        errorMessage = t("roomNotFound");
      } else if (error.response?.status === 403) {
        errorMessage = tCommon("permissionDenied");
      } else if (error.response?.status === 401) {
        errorMessage = tCommon("authenticationFailed");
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

  if (!room) return null;

  return (
    <Modal isOpen={isOpen} placement="center" size="md" onClose={handleClose}>
      <ModalContent>
        {(_onClose) => (
          <>
            <ModalHeader className="flex items-center justify-start gap-1 text-[#FF3B30]">
              <WarningFillIcon size={36} />
              {t("deleteConfirmation")}
            </ModalHeader>
            <ModalBody>
              <p className="text-sm md:text-base">
                {t("deleteConfirmMessage")}
              </p>
            </ModalBody>
            <ModalFooter>
              <div className="flex flex-row gap-2 w-full justify-end">
                <DangerDeleteButton
                  disabled={isDeleting}
                  onClick={handleConfirmDelete}
                >
                  {isDeleting ? tCommon("deleting") : tCommon("delete")}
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

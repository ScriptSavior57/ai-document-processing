"use client";

import type { RoomResponseType } from "@/types/room-types";

import React, { useState, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { roomService } from "@/lib/services/room-service";
import { ListAltAddIcon } from "@/components/icons";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { Heading } from "@/components/common/heading";

interface RoomEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  room: RoomResponseType | null;
}

export default function RoomEditModal({
  isOpen,
  onClose,
  onSuccess,
  room,
}: RoomEditModalProps) {
  const { t } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");

  useEffect(() => {
    if (room && isOpen) {
      setName(room.name || "");
    }
  }, [room, isOpen]);

  const resetForm = () => {
    if (room) {
      setName(room.name || "");
    } else {
      setName("");
    }
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!room) return;

    setIsLoading(true);

    try {
      // Check if there are any changes
      const hasChanges = name !== room.name;

      if (hasChanges) {
        const updateData = {
          name,
        };

        await roomService.updateRoom(room.id, updateData);

        addToast({
          timeout: 2000,
          title: tCommon("success"),
          description: t("updateSuccess"),
          color: "success",
        });

        onSuccess?.();
        onClose();
      } else {
        onClose();
      }
    } catch (error: any) {
      let errorMessage = t("updateFailed");

      if (error.response?.status === 400) {
        errorMessage = tCommon("badRequest");
      } else if (error.response?.status === 404) {
        errorMessage = t("roomNotFound");
      } else if (error.response?.status === 500) {
        errorMessage = tCommon("serverError");
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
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

  if (!room) return null;

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("roomEdit")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder={t("enterRoomName")}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isLoading} type="submit">
            {tCommon("save")}
          </PrimaryButton>
          <TertiaryButton disabled={isLoading} onClick={handleClose}>
            {tCommon("cancel")}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

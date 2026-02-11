"use client";

import type { RoomCreateRequestType } from "@/types/room-types";

import React, { useState } from "react";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";

import EditModal from "@/components/common/edit-modal";
import { Heading } from "@/components/common/heading";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { CustomSelect } from "@/components/common/custom-heroui/custom-select";
import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { ListAltAddIcon } from "@/components/icons";
import { roomService } from "@/lib/services/room-service";

interface RoomRegisterModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  jobId: string;
  generationId?: string;
}

export default function RoomRegisterModal({
  isOpen,
  onClose,
  onSuccess,
  jobId,
  generationId,
}: RoomRegisterModalProps) {
  const { t } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");

  // Form state
  const [name, setName] = useState("");
  const [uploadedDrawingType, setUploadedDrawingType] = useState("");
  const [fileId, setFileId] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  // Drawing type options based on backend enum
  const drawingTypeOptions = [
    { key: "design", label: t("drawingTypes.design"), value: "design" },
    {
      key: "structure",
      label: t("drawingTypes.structure"),
      value: "structure",
    },
    {
      key: "electrical",
      label: t("drawingTypes.electrical"),
      value: "electrical",
    },
    {
      key: "mechanical",
      label: t("drawingTypes.mechanical"),
      value: "mechanical",
    },
    { key: "other", label: t("drawingTypes.other"), value: "other" },
  ];

  const handleClose = () => {
    if (!isLoading) {
      // Reset form
      setName("");
      setUploadedDrawingType("");
      setFileId("");
      onClose();
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!name.trim()) {
      addToast({
        color: "danger",
        title: tCommon("error"),
        description: t("roomNameRequired"),
      });

      return;
    }

    setIsLoading(true);

    try {
      const roomData: RoomCreateRequestType = {
        name: name.trim(),
        jobId,
        generationId: generationId || undefined,
        uploadedDrawingType: uploadedDrawingType.trim() || undefined,
        fileId: fileId.trim() || undefined,
      };

      await roomService.createRoom(roomData);

      addToast({
        color: "success",
        title: tCommon("success"),
        description: t("roomCreatedSuccessfully"),
      });

      handleClose();
      onSuccess?.();
    } catch (error: any) {
      console.error("Error creating room:", error);
      addToast({
        color: "danger",
        title: tCommon("error"),
        description: error?.response?.data?.message || t("failedToCreateRoom"),
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("roomRegister")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={t("roomName")}
            placeholder={t("enterRoomName")}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <CustomSelect
            className="w-full"
            label={t("uploadedDrawingType")}
            options={drawingTypeOptions}
            placeholder={t("selectUploadedDrawingType")}
            value={uploadedDrawingType}
            onSelectionChange={(value) => setUploadedDrawingType(value)}
          />
          <CustomInput
            className="w-full"
            label={t("fileId")}
            placeholder={t("enterFileId")}
            value={fileId}
            onChange={(e) => setFileId(e.target.value)}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isLoading} type="submit">
            {t("addRoom")}
          </PrimaryButton>
          <TertiaryButton
            disabled={isLoading}
            type="button"
            onClick={handleClose}
          >
            {tCommon("cancel")}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

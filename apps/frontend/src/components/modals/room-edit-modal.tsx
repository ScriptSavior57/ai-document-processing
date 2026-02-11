"use client";

import { FormEvent, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import EditModal from "../common/edit-modal";
import { PrimaryButton, TertiaryButton } from "../common/button";
import { CustomInput } from "../common/custom-heroui";
import { Heading } from "../common/heading";
import { ListAltAddIcon } from "../icons";

import { RoomCreateRequestType } from "@/types/room-types";

const defaultFormData = {
  name: "",
  fileId: null,
  generationId: "",
  floorId: "",
};

type RoomEditModalProps = {
  open: boolean;
  data?: RoomCreateRequestType;
  onClose: () => void;
  onSubmit?: (data: RoomCreateRequestType) => void;
};

export default function RoomEditModal({
  open,
  data,
  onClose,
  onSubmit,
}: RoomEditModalProps) {
  const { t } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");

  const [formData, setFormData] =
    useState<RoomCreateRequestType>(defaultFormData);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (onSubmit) {
      onSubmit(formData);
    }
  };

  useEffect(() => {
    if (open) {
      setFormData(data ?? defaultFormData);
    }
  }, [data, open]);

  return (
    <EditModal open={open} onClose={onClose}>
      <Heading
        className="text-main-primary"
        icon={<ListAltAddIcon className="text-main-primary" />}
        title={data ? t("editRoom") : t("createRoom")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4 mt-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder={t("enterRoomName")}
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton type="submit">
            {data ? tCommon("edit") : tCommon("create")}
          </PrimaryButton>
          <TertiaryButton onClick={onClose}>{tCommon("cancel")}</TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

"use client";

import type {
  FloorCreateRequestType,
  FloorResponseType,
} from "@/types/floor-types";

import { useState, useEffect, FormEvent } from "react";
import { useTranslation } from "react-i18next";

import EditModal from "../common/edit-modal";
import { PrimaryButton, TertiaryButton } from "../common/button";
import { CustomInput } from "../common/custom-heroui";
import { Heading } from "../common/heading";
import { ListAltAddIcon } from "../icons";

type FloorEditModalProps = {
  isOpen?: boolean;
  floor?: FloorResponseType | null;
  jobId: string;
  onClose: () => void;
  onSave?: (data: FloorCreateRequestType) => void;
};

const defaultFormData: FloorCreateRequestType = {
  name: "",
  jobId: "",
};

export default function FloorEditModal({
  isOpen,
  floor,
  jobId,
  onClose,
  onSave,
}: FloorEditModalProps) {
  const { t } = useTranslation("floors");
  const { t: tCommon } = useTranslation("common");

  const [formData, setFormData] =
    useState<FloorCreateRequestType>(defaultFormData);

  useEffect(() => {
    if (isOpen) {
      if (floor) {
        setFormData({
          name: floor.name || "",
          jobId: jobId,
        });
      } else {
        setFormData({
          name: "",
          jobId: jobId,
        });
      }
    }
  }, [isOpen, floor, jobId]);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (onSave && formData.name.trim()) {
      onSave(formData);
    }
  };

  const handleClose = () => {
    onClose();
  };

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={<ListAltAddIcon />}
        title={floor ? t("editFloor") : t("createFloor")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={t("fileName", { ns: "common" })}
            placeholder=""
            value={formData.name || ""}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton type="submit">
            {floor ? t("updateFloor") : t("createFloor")}
          </PrimaryButton>
          <TertiaryButton onClick={handleClose}>
            {tCommon("cancel")}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

"use client";

import type { EquipmentResponseType } from "@/types/equipment-types";

import React, { useState, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { equipmentService } from "@/lib/services/equipment-service";
import { ListAltAddIcon } from "@/components/icons";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { Heading } from "@/components/common/heading";

interface EquipmentEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  equipment: EquipmentResponseType | null;
}

export default function EquipmentEditModal({
  isOpen,
  onClose,
  onSuccess,
  equipment,
}: EquipmentEditModalProps) {
  const { t } = useTranslation("equipments");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");

  useEffect(() => {
    if (equipment && isOpen) {
      setName(equipment.name || "");
      setCode(equipment.code || "");
    }
  }, [equipment, isOpen]);

  const resetForm = () => {
    if (equipment) {
      setName(equipment.name || "");
      setCode(equipment.code || "");
    } else {
      setName("");
      setCode("");
    }
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!equipment) return;

    setIsLoading(true);

    try {
      // Check if there are any changes
      const hasChanges = name !== equipment.name || code !== equipment.code;

      if (hasChanges) {
        const updateData = {
          name,
          code,
        };

        await equipmentService.updateEquipment(equipment.id, updateData);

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
        errorMessage = t("equipmentNotFound");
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

  if (!equipment) return null;

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("equipmentEdit")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder={t("enterEquipmentName")}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <CustomInput
            className="w-full"
            label={tCommon("code")}
            placeholder={t("enterEquipmentCode")}
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isLoading} type="submit">
            {tCommon("edit")}
          </PrimaryButton>
          <TertiaryButton disabled={isLoading} onClick={handleClose}>
            {tCommon("cancel")}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

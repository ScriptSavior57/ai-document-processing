"use client";

import React, { useState, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { equipmentService } from "@/lib/services/equipment-service";
import { ListAltAddIcon } from "@/components/icons";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { CustomSelect } from "@/components/common/custom-heroui/custom-select";
import { Heading } from "@/components/common/heading";

interface EquipmentRegisterModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  jobId: string;
}

// Available equipment statuses
const AVAILABLE_ELEMENT_STATUSES = [
  { key: "Available", label: "statusAvailable", value: "Available" },
  { key: "In Use", label: "statusInUse", value: "In Use" },
];

export default function EquipmentRegisterModal({
  isOpen,
  onClose,
  onSuccess,
  jobId,
}: EquipmentRegisterModalProps) {
  const { t } = useTranslation("equipments");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [status, setStatus] = useState<string>("Available");

  useEffect(() => {
    resetForm();
  }, [isOpen]);

  const resetForm = () => {
    setName("");
    setCode("");
    setStatus("Available");
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    const equipmentPayload = {
      name,
      code: code || null,
      status: status,
      jobId: jobId,
    };

    try {
      await equipmentService.createEquipment(jobId, equipmentPayload);

      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("equipmentCreated"),
        color: "success",
      });
      resetForm();
      onClose();
      onSuccess?.();
    } catch (error: any) {
      let errorMessage = t("equipmentCreateFailed");

      if (error.response) {
        if (error.response.status === 401) {
          errorMessage = tCommon("authenticationFailed");
        } else if (error.response.status === 403) {
          errorMessage = tCommon("permissionDenied");
        } else if (error.response.status === 400) {
          const responseData = error.response.data;

          if (responseData?.message) {
            errorMessage = responseData.message;
          } else if (
            responseData?.errors &&
            Array.isArray(responseData.errors) &&
            responseData.errors.length > 0
          ) {
            errorMessage = responseData.errors
              .map((err: any) => err.message || err)
              .join(", ");
          } else if (typeof responseData === "string") {
            errorMessage = responseData;
          }
        } else if (error.response.status === 409) {
          errorMessage = t("equipmentExists");
        }
      } else if (error.request) {
        errorMessage = tCommon("networkError");
      }

      addToast({
        timeout: 4000,
        title: tCommon("createFailed"),
        description: errorMessage,
        color: "danger",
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
        title={t("equipmentRegister")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={t("equipmentName")}
            placeholder=""
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <CustomInput
            className="w-full"
            label={t("equipmentCode")}
            placeholder=""
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
          <CustomSelect
            required
            className="w-full"
            label={t("equipmentStatus")}
            options={AVAILABLE_ELEMENT_STATUSES.map((s) => ({
              ...s,
              label: t(s.label),
            }))}
            placeholder=""
            value={status}
            onSelectionChange={(value) => setStatus(value)}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isLoading} type="submit">
            {t("addEquipment")}
          </PrimaryButton>
          <TertiaryButton disabled={isLoading} onClick={handleClose}>
            {tCommon("cancel")}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

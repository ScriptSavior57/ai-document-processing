"use client";

import React, { useState, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { drawingService } from "@/lib/services/drawing-service";
import { ListAltAddIcon } from "@/components/icons";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { CustomSelect } from "@/components/common/custom-heroui/custom-select";
import { Heading } from "@/components/common/heading";

interface DrawingRegisterModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  jobId: string;
}

// Available drawing types using English values for extractedType
const AVAILABLE_DRAWING_TYPES = [
  {
    key: "Architecture",
    value: "Architecture",
    label: "Architecture",
  },
  {
    key: "Design Drawing",
    value: "Design Drawing",
    label: "Design Drawing",
  },
  {
    key: "Structural Drawing",
    value: "Structural Drawing",
    label: "Structural Drawing",
  },
  {
    key: "Electrical Equipment Drawing",
    value: "Electrical Equipment Drawing",
    label: "Electrical Equipment Drawing",
  },
  {
    key: "Mechanical Equipment Drawing",
    value: "Mechanical Equipment Drawing",
    label: "Mechanical Equipment Drawing",
  },
  {
    key: "Other",
    value: "Other",
    label: "Other",
  },
];

export default function DrawingRegisterModal({
  isOpen,
  onClose,
  onSuccess,
  jobId,
}: DrawingRegisterModalProps) {
  const { t } = useTranslation("diagrams");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");
  const [type, setType] = useState<string>("Other");

  useEffect(() => {
    resetForm();
  }, [isOpen]);

  const resetForm = () => {
    setName("");
    setType("Other");
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    const drawingPayload = {
      name,
      jobId: jobId,
      extractedType: type, // Use 'type' field for extracted type
    };

    try {
      await drawingService.createDrawing(drawingPayload);

      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("createSuccess"),
        color: "success",
      });
      resetForm();
      onClose();
      onSuccess?.();
    } catch (error: any) {
      let errorMessage = t("failedToCreate");

      if (error.response) {
        if (error.response.status === 401) {
          errorMessage = t("authenticationFailedCreate");
        } else if (error.response.status === 403) {
          errorMessage = t("permissionDeniedCreate");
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
          errorMessage = t("drawingExists");
        }
      } else if (error.request) {
        errorMessage = tCommon("networkError");
      }

      addToast({
        timeout: 4000,
        title: t("createFailed"),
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
        title={t("drawingRegister")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder={t("enterDrawingName")}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <CustomSelect
            required
            className="w-full"
            label={tCommon("type")}
            options={AVAILABLE_DRAWING_TYPES.map((drawingType) => ({
              ...drawingType,
              label: t(`types.${drawingType.value}`),
            }))}
            placeholder={t("selectDrawingType")}
            value={type}
            onSelectionChange={(value) => setType(value)}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isLoading} type="submit">
            {tCommon("create")}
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

// Legacy export for backward compatibility
export { DrawingRegisterModal as DiagramRegisterModal };

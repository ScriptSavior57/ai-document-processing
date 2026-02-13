"use client";

import type { DrawingResponseType } from "@/types/drawing-types";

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

interface DrawingEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  drawing: DrawingResponseType | null;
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

export default function DrawingEditModal({
  isOpen,
  onClose,
  onSuccess,
  drawing,
}: DrawingEditModalProps) {
  const { t } = useTranslation("diagrams");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");
  const [type, setType] = useState<string>("Other");

  useEffect(() => {
    if (drawing && isOpen) {
      setName(drawing.name || "");
      setType(drawing.extractedType || "Other");
    }
  }, [drawing, isOpen]);

  const resetForm = () => {
    if (drawing) {
      setName(drawing.name || "");
      setType(drawing.extractedType || "Other");
    } else {
      setName("");
      setType("Other");
    }
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!drawing) return;

    setIsLoading(true);

    try {
      // Check if there are any changes
      const currentType = drawing.extractedType;
      const hasChanges = name !== drawing.name || type !== currentType;

      if (hasChanges) {
        const updateData = {
          name,
          extractedType: type, // Use extractedType field to match backend expectations
        };

        await drawingService.updateDrawing(drawing.id, updateData);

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
        errorMessage = t("drawingNotFound");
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

  if (!drawing) return null;

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("drawingEdit")}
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
            onSelectionChange={(value: string) => setType(value)}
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

// Legacy export for backward compatibility
export { DrawingEditModal as DiagramEditModal };

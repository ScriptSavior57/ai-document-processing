"use client";

import type { TableFigureResponseType } from "@/types/table-figure-types";

import React, { useState, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { tableFigureService } from "@/lib/services/table-figure-service";
import { ListAltAddIcon } from "@/components/icons";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { Heading } from "@/components/common/heading";

interface TableFigureEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  figure: TableFigureResponseType | null;
}

export default function TableFigureEditModal({
  isOpen,
  onClose,
  onSuccess,
  figure,
}: TableFigureEditModalProps) {
  const { t } = useTranslation("figures");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");

  useEffect(() => {
    if (figure && isOpen) {
      setName(figure.name || "");
    }
  }, [figure, isOpen]);

  const resetForm = () => {
    if (figure) {
      setName(figure.name || "");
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
    if (!figure) return;

    setIsLoading(true);

    try {
      // Check if there are any changes
      const hasChanges = name !== figure.name;

      if (hasChanges) {
        const updateData = {
          name,
        };

        await tableFigureService.updateTableFigure(figure.id, updateData);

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
        errorMessage = t("tableFigureNotFound");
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

  if (!figure) return null;

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("tableFigureEdit")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder={t("enterTableFigureName")}
            value={name}
            onChange={(e) => setName(e.target.value)}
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

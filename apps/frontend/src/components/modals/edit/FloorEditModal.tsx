"use client";

import type { FloorResponseType } from "@/types/floor-types";

import React, { useState, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { floorService } from "@/lib/services/floor-service";
import { ListAltAddIcon } from "@/components/icons";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { Heading } from "@/components/common/heading";

interface FloorEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  floor: FloorResponseType | null;
}

export default function FloorEditModal({
  isOpen,
  onClose,
  onSuccess,
  floor,
}: FloorEditModalProps) {
  const { t } = useTranslation("floors");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");

  useEffect(() => {
    if (floor && isOpen) {
      setName(floor.name || "");
    }
  }, [floor, isOpen]);

  const resetForm = () => {
    if (floor) {
      setName(floor.name || "");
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
    if (!floor) return;

    setIsLoading(true);

    try {
      // Check if there are any changes
      const hasChanges = name !== floor.name;

      if (hasChanges) {
        const updateData = {
          name,
        };

        await floorService.saveFloor(updateData, floor.id);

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
        errorMessage = t("floorNotFound");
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

  if (!floor) return null;

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("floorEdit")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder={t("enterFloorName")}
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

"use client";

import type { EquipmentExpandedResponseType } from "@/types/equipment-types";

import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import {
  Modal,
  ModalBody,
  ModalContent,
  ModalHeader,
  Input,
  addToast,
} from "@heroui/react";

import { equipmentService } from "@/lib/services/equipment-service";
import { downloadService } from "@/lib/services/download-service";
import LoadingIndicator from "@/components/common/loading-indicator";
import { PrimaryButton } from "@/components/common/button";

interface EquipmentDetailProps {
  equipmentId: string | null;
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
}

export default function EquipmentDetail({
  equipmentId,
  isOpen,
  onClose,
  onSuccess,
}: EquipmentDetailProps) {
  const { t } = useTranslation("equipments");
  const { t: tCommon } = useTranslation("common");
  const [equipment, setEquipment] =
    useState<EquipmentExpandedResponseType | null>(null);
  const [loading, setLoading] = useState(false);
  const [imageSrc, setImageSrc] = useState<string>("");
  const [imageLoading, setImageLoading] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editedName, setEditedName] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    if (equipmentId && isOpen) {
      setLoading(true);
      setImageSrc("");
      setIsEditing(false);
      setShowDeleteConfirm(false);
      equipmentService
        .getEquipment(equipmentId)
        .then((data) => {
          setEquipment(data);
          setEditedName(data.name || "");

          if (data.fileId && data.jobId) {
            setImageLoading(true);

            const thumbnailPath = `${data.jobId}/extracted/equipments/thumbnails/${data.fileId}.png`;

            downloadService
              .getThumbnailBlob(thumbnailPath)
              .then((blob) => setImageSrc(URL.createObjectURL(blob)))
              .catch((error) => console.error("Failed to fetch image:", error))
              .finally(() => setImageLoading(false));
          }
        })
        .catch((error) => {
          console.error("Failed to fetch equipment:", error);
        })
        .finally(() => setLoading(false));
    }
  }, [equipmentId, isOpen]);

  useEffect(() => {
    return () => {
      if (imageSrc) URL.revokeObjectURL(imageSrc);
    };
  }, [imageSrc]);

  const handleSave = async () => {
    if (!equipmentId || !editedName.trim()) return;

    setIsSaving(true);
    try {
      await equipmentService.updateEquipment(equipmentId, {
        name: editedName.trim(),
      });
      addToast({
        title: t("updateSuccess"),
        color: "success",
        timeout: 3000,
      });
      setIsEditing(false);
      if (equipment) {
        setEquipment({ ...equipment, name: editedName.trim() });
      }
      onSuccess?.();
    } catch {
      addToast({
        title: t("updateFailed"),
        color: "danger",
        timeout: 3000,
      });
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!equipmentId) return;

    setIsDeleting(true);
    try {
      await equipmentService.softDeleteEquipment(equipmentId);
      addToast({
        title: t("deleteSuccess"),
        color: "success",
        timeout: 3000,
      });
      onSuccess?.();
      onClose();
    } catch {
      addToast({
        title: t("deleteFailed"),
        color: "danger",
        timeout: 3000,
      });
    } finally {
      setIsDeleting(false);
      setShowDeleteConfirm(false);
    }
  };

  return (
    <Modal isOpen={isOpen} radius="lg" size="xl" onClose={onClose}>
      <ModalContent>
        <ModalHeader className="flex justify-between items-center">
          <span>{t("equipmentDetail")}</span>
          {!loading && equipment && !isEditing && !showDeleteConfirm && (
            <div className="flex gap-2">
              <button
                className="p-2 hover:bg-gray-100 rounded"
                onClick={() => setIsEditing(true)}
              >
                <svg className="w-5 h-5 text-main-primary" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M13.26 3.6L5.05 12.29C4.74 12.62 4.44 13.27 4.38 13.72L4.01 16.96C3.88 18.13 4.72 18.93 5.88 18.73L9.1 18.18C9.55 18.1 10.18 17.77 10.49 17.43L18.7 8.74C20.12 7.24 20.76 5.53 18.55 3.44C16.35 1.37 14.68 2.1 13.26 3.6Z" />
                </svg>
              </button>
              <button
                className="p-2 hover:bg-gray-100 rounded"
                onClick={() => setShowDeleteConfirm(true)}
              >
                <svg className="w-5 h-5 text-danger" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M21.07 5.23C19.46 5.07 17.85 4.95 16.23 4.86V4.85L16.01 3.55C15.86 2.63 15.64 1.25 13.3 1.25H10.68C8.35 1.25 8.13 2.57 7.97 3.52L7.76 4.82C6.83 4.88 5.9 4.94 4.97 5.03L2.93 5.23C2.51 5.27 2.21 5.64 2.25 6.05C2.29 6.46 2.65 6.76 3.07 6.72L5.11 6.52C10.35 6 15.63 6.2 20.93 6.73C21.36 6.77 21.72 6.47 21.76 6.05C21.8 5.64 21.5 5.27 21.07 5.23Z" />
                  <path d="M19.23 8.14C18.99 7.89 18.66 7.75 18.32 7.75H5.68C5.34 7.75 5.01 7.89 4.77 8.14C4.53 8.39 4.41 8.73 4.43 9.08L5.05 19.34C5.16 20.86 5.3 22.76 8.79 22.76H15.21C18.7 22.76 18.84 20.87 18.95 19.34L19.57 9.09C19.59 8.73 19.47 8.39 19.23 8.14Z" />
                </svg>
              </button>
            </div>
          )}
        </ModalHeader>
        <ModalBody>
          {loading ? (
            <div className="flex justify-center items-center py-12">
              <LoadingIndicator size="lg" />
            </div>
          ) : equipment ? (
            <div className="space-y-4 pb-4">
              {showDeleteConfirm ? (
                <div className="space-y-4">
                  <p className="text-body-m text-text-black">
                    {t("deleteConfirmMessage")}
                  </p>
                  <div className="flex gap-2 justify-end">
                    <button
                      className="px-4 py-2 border-2 border-gray-300 rounded-lg hover:bg-gray-50"
                      disabled={isDeleting}
                      onClick={() => setShowDeleteConfirm(false)}
                    >
                      {tCommon("cancel")}
                    </button>
                    <button
                      className="px-4 py-2 bg-danger text-white rounded-lg hover:bg-danger/90 disabled:opacity-50"
                      disabled={isDeleting}
                      onClick={handleDelete}
                    >
                      {isDeleting ? tCommon("deleting") : tCommon("delete")}
                    </button>
                  </div>
                </div>
              ) : (
                <>
                  {(imageSrc || imageLoading) && (
                    <div className="w-full">
                      {imageLoading ? (
                        <div className="flex justify-center items-center h-48 bg-gray-100 rounded">
                          <LoadingIndicator size="md" />
                        </div>
                      ) : imageSrc ? (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img
                          alt={equipment.name}
                          className="w-full h-auto rounded"
                          src={imageSrc}
                        />
                      ) : null}
                    </div>
                  )}
                  <div className="flex items-center">
                    <p className="w-32 text-body-m text-text-grey">
                      {tCommon("name")}
                    </p>
                    {isEditing ? (
                      <Input
                        className="flex-1"
                        value={editedName}
                        onValueChange={setEditedName}
                      />
                    ) : (
                      <div className="text-body-m-bold text-text-black">
                        {equipment.name || tCommon("notAvailable")}
                      </div>
                    )}
                  </div>
                  <div className="flex items-center">
                    <p className="w-32 text-body-m text-text-grey">ID</p>
                    <div className="text-body-m text-text-black">
                      {equipment.id}
                    </div>
                  </div>
                  {isEditing && (
                    <div className="flex gap-2 justify-end">
                      <PrimaryButton
                        disabled={isSaving}
                        onClick={() => {
                          setIsEditing(false);
                          setEditedName(equipment.name || "");
                        }}
                      >
                        {tCommon("cancel")}
                      </PrimaryButton>
                      <PrimaryButton
                        disabled={isSaving || !editedName.trim()}
                        onClick={handleSave}
                      >
                        {isSaving ? tCommon("saving") : tCommon("save")}
                      </PrimaryButton>
                    </div>
                  )}
                </>
              )}
            </div>
          ) : (
            <div className="text-center text-gray-500 py-8">
              {tCommon("noData")}
            </div>
          )}
        </ModalBody>
      </ModalContent>
    </Modal>
  );
}

"use client";

import React, { useState, useEffect } from "react";
import {
  Modal,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalFooter,
  Button,
} from "@heroui/react";
import { useTranslation } from "react-i18next";

import { PolygonEditor } from "../common/polygon-editor";

interface RoomPolygonDrawModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (points: number[]) => Promise<void>;
  imageSrc: string;
  imageWidth: number;
  imageHeight: number;
  initialPoints?: number[]; // Flat array [x1, y1, x2, y2, ...]
  roomName?: string;
  mode?: "create" | "edit";
}

export const RoomPolygonDrawModal: React.FC<RoomPolygonDrawModalProps> = ({
  isOpen,
  onClose,
  onSave,
  imageSrc,
  imageWidth,
  imageHeight,
  initialPoints = [],
  roomName = "",
  mode = "create",
}) => {
  const { t } = useTranslation("common");
  const [points, setPoints] = useState<number[]>(initialPoints);
  const [isSaving, setIsSaving] = useState(false);

  // Reset points when modal opens with new initial points
  useEffect(() => {
    if (isOpen) {
      setPoints(initialPoints.length > 0 ? initialPoints : []);
    }
  }, [isOpen, initialPoints]);

  const handlePointsChange = (newPoints: number[]) => {
    setPoints(newPoints);
  };

  const handleSave = async () => {
    if (points.length < 6) {
      // Need at least 3 points (6 values)
      alert(t("polygonMinimumPoints") || "Please add at least 3 points");

      return;
    }

    setIsSaving(true);
    try {
      await onSave(points);
      onClose();
    } catch (error) {
      console.error("Failed to save polygon:", error);
      alert(t("saveFailed") || "Failed to save polygon");
    } finally {
      setIsSaving(false);
    }
  };

  const handleCancel = () => {
    setPoints(initialPoints);
    onClose();
  };

  const handleResetPoints = () => {
    if (
      confirm(t("confirmReset") || "Are you sure you want to reset all points?")
    ) {
      setPoints([]);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      scrollBehavior="inside"
      size="5xl"
      onClose={handleCancel}
    >
      <ModalContent>
        <ModalHeader className="flex flex-col gap-1">
          {mode === "edit"
            ? `${t("edit")} ${roomName} - ${t("polygon")}`
            : `${t("draw")} ${t("room")} ${t("polygon")}`}
        </ModalHeader>
        <ModalBody>
          <div className="flex flex-col gap-4">
            <div className="bg-gray-50 p-4 rounded-lg">
              <PolygonEditor
                editable={true}
                fillColor="rgba(16, 185, 129, 0.3)"
                imageHeight={imageHeight}
                imageSrc={imageSrc}
                imageWidth={imageWidth}
                initialPoints={points}
                pointRadius={8}
                strokeColor="#10b981"
                onPointsChange={handlePointsChange}
              />
            </div>

            {points.length === 0 && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <p className="text-blue-800 text-sm">
                  {t("polygonStartInstructions") ||
                    "Click on the image to start drawing the room polygon. You need at least 3 points to create a valid polygon."}
                </p>
              </div>
            )}
          </div>
        </ModalBody>
        <ModalFooter>
          <div className="flex justify-between w-full">
            <Button
              color="danger"
              isDisabled={points.length === 0 || isSaving}
              variant="light"
              onPress={handleResetPoints}
            >
              {t("reset") || "Reset"}
            </Button>
            <div className="flex gap-2">
              <Button
                color="default"
                isDisabled={isSaving}
                variant="light"
                onPress={handleCancel}
              >
                {t("cancel")}
              </Button>
              <Button
                color="primary"
                isDisabled={points.length < 6}
                isLoading={isSaving}
                onPress={handleSave}
              >
                {t("save")}
              </Button>
            </div>
          </div>
        </ModalFooter>
      </ModalContent>
    </Modal>
  );
};

export default RoomPolygonDrawModal;

"use client";

import type { RoomResponseType } from "@/types/room-types";

import React, { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";

import EditModal from "../../common/edit-modal";

import { PrimaryButton } from "@/components/common/button/primary-button";
import { TertiaryButton } from "@/components/common/button/tertiary-button";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { CustomSelect } from "@/components/common/custom-heroui/custom-select";
import { Heading } from "@/components/common/heading";
import { ListAltAddIcon } from "@/components/icons";
import { roomService } from "@/lib/services/room-service";
import { drawingRoomApi } from "@/lib/services/drawing-room-service";

interface DrawingRoomRegisterModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  drawingId: string;
  jobId: string;
  generationId?: string;
  backgroundImageSize?: { width: number; height: number };
}

export default function DrawingRoomRegisterModal({
  isOpen,
  onClose,
  onSuccess,
  drawingId,
  jobId,
  backgroundImageSize,
}: DrawingRoomRegisterModalProps) {
  const { t } = useTranslation("diagrams");
  const { t: tCommon } = useTranslation("common");
  const { t: tRooms } = useTranslation("rooms");

  // Form state
  const [roomId, setRoomId] = useState("");
  const [topLeftX, setTopLeftX] = useState("");
  const [topLeftY, setTopLeftY] = useState("");
  const [bottomRightX, setBottomRightX] = useState("");
  const [bottomRightY, setBottomRightY] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [rooms, setRooms] = useState<RoomResponseType[]>([]);

  // Load rooms when modal opens
  useEffect(() => {
    if (isOpen && jobId) {
      loadRooms();
    }
  }, [isOpen, jobId]);

  const loadRooms = async () => {
    try {
      const response = await roomService.getRooms({
        jobId,
      });

      setRooms(response.items || []);
    } catch (error) {
      console.error("Failed to load rooms:", error);
      setRooms([]);
    }
  };

  const roomOptions = rooms.map((room) => ({
    key: room.id,
    label: room.name,
    value: room.id,
  }));

  const handleClose = () => {
    if (!isLoading) {
      // Reset form
      setRoomId("");
      setTopLeftX("");
      setTopLeftY("");
      setBottomRightX("");
      setBottomRightY("");
      onClose();
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!roomId || !topLeftX || !topLeftY || !bottomRightX || !bottomRightY) {
      return;
    }

    setIsLoading(true);
    try {
      // Convert string inputs to numbers
      const topLeft = {
        x: parseFloat(topLeftX),
        y: parseFloat(topLeftY),
      };
      const bottomRight = {
        x: parseFloat(bottomRightX),
        y: parseFloat(bottomRightY),
      };

      // Create the drawing-room relation
      const createRequest = {
        drawingId,
        roomId,
        bboxRelative: {
          top_left: topLeft,
          bottom_right: bottomRight,
        },
        backgroundImageSize: backgroundImageSize,
      };

      await drawingRoomApi.createDrawingRoom(createRequest);

      // Success callback
      if (onSuccess) {
        onSuccess();
      }

      handleClose();
    } catch (error: any) {
      console.error("Failed to create drawing-room relation:", error);

      // Check if it's a duplicate relation error
      const errorMessage =
        error?.response?.data?.messages?.[0]?.message ||
        error?.message ||
        "Unknown error";

      if (errorMessage.includes("already exists")) {
        alert(t("relationAlreadyExists"));
      } else {
        alert(t("failedToCreateRelation"));
      }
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
        title={t("drawingRoomRegister")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomSelect
            required
            className="w-full"
            label={tRooms("roomName")}
            options={roomOptions}
            placeholder={tRooms("selectRoom")}
            value={roomId}
            onSelectionChange={(value) => setRoomId(value)}
          />

          {backgroundImageSize && (
            <div className="text-sm text-gray-600 p-3 bg-gray-50 rounded-lg">
              <p className="font-medium mb-1">
                {t("backgroundImageResolution")}:
              </p>
              <p>
                {backgroundImageSize.width} × {backgroundImageSize.height}{" "}
                {tCommon("pixels")}
              </p>
            </div>
          )}

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <h4 className="font-medium text-sm">{t("topLeftPoint")}</h4>
              <CustomInput
                required
                className="w-full"
                label={t("xCoordinate")}
                placeholder="0.0"
                value={topLeftX}
                onChange={(e) => setTopLeftX(e.target.value)}
              />
              <CustomInput
                required
                className="w-full"
                label={t("yCoordinate")}
                placeholder="0.0"
                value={topLeftY}
                onChange={(e) => setTopLeftY(e.target.value)}
              />
            </div>

            <div className="space-y-2">
              <h4 className="font-medium text-sm">{t("bottomRightPoint")}</h4>
              <CustomInput
                required
                className="w-full"
                label={t("xCoordinate")}
                placeholder="1.0"
                value={bottomRightX}
                onChange={(e) => setBottomRightX(e.target.value)}
              />
              <CustomInput
                required
                className="w-full"
                label={t("yCoordinate")}
                placeholder="1.0"
                value={bottomRightY}
                onChange={(e) => setBottomRightY(e.target.value)}
              />
            </div>
          </div>

          <div className="text-xs text-gray-500 p-2 bg-blue-50 rounded">
            {t("coordinateHelp")}
          </div>
        </div>

        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isLoading} type="submit">
            {t("createRelation")}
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

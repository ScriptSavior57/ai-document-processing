"use client";

import type { RoomExpandResponseType } from "@/types/room-types";

import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Modal, ModalBody, ModalContent, ModalHeader } from "@heroui/react";

import { roomService } from "@/lib/services/room-service";
import { downloadService } from "@/lib/services/download-service";
import LoadingIndicator from "@/components/common/loading-indicator";
import RoomEditModal from "@/components/modals/edit/RoomEditModal";
import RoomDeleteModal from "@/components/modals/delete/RoomDeleteModal";
import { PrimaryButton, DangerDeleteButton } from "@/components/common/button";

interface RoomDetailProps {
  roomId: string | null;
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
}

export default function RoomDetail({
  roomId,
  isOpen,
  onClose,
  onSuccess,
}: RoomDetailProps) {
  const { t } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");
  const [room, setRoom] = useState<RoomExpandResponseType | null>(null);
  const [loading, setLoading] = useState(false);
  const [imageSrc, setImageSrc] = useState<string>("");
  const [imageLoading, setImageLoading] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);

  useEffect(() => {
    if (roomId && isOpen) {
      setLoading(true);
      setImageSrc("");
      roomService
        .getRoom(roomId)
        .then((data) => {
          setRoom(data);

          if (data.jobId) {
            setImageLoading(true);
            downloadService
              .getThumbnailBlob(
                `${data.jobId}/extracted/rooms/thumbnails/${roomId}.png`,
              )
              .then((blob) => setImageSrc(URL.createObjectURL(blob)))
              .catch(() => setImageSrc(""))
              .finally(() => setImageLoading(false));
          }
        })
        .catch((error) => {
          console.error("Failed to fetch room:", error);
        })
        .finally(() => setLoading(false));
    }
  }, [roomId, isOpen]);

  useEffect(() => {
    return () => {
      if (imageSrc) URL.revokeObjectURL(imageSrc);
    };
  }, [imageSrc]);

  const handleEditSuccess = () => {
    setIsEditModalOpen(false);
    // Reload room data
    if (roomId) {
      roomService.getRoom(roomId).then((data) => {
        setRoom(data);
      });
    }
    onSuccess?.();
  };

  const handleDeleteSuccess = () => {
    setIsDeleteModalOpen(false);
    onClose();
    onSuccess?.();
  };

  return (
    <>
      <Modal isOpen={isOpen} radius="lg" size="xl" onClose={onClose}>
        <ModalContent>
          <ModalHeader className="flex justify-between items-center">
            <span>{t("roomDetail")}</span>
          </ModalHeader>
          <ModalBody>
            {loading ? (
              <div className="flex justify-center items-center py-12">
                <LoadingIndicator size="lg" />
              </div>
            ) : room ? (
              <div className="space-y-4 pb-4">
                <div className="w-full flex justify-center">
                  {imageLoading ? (
                    <div className="flex justify-center items-center w-[120px] h-[120px] bg-gray-100 rounded">
                      <LoadingIndicator size="md" />
                    </div>
                  ) : imageSrc ? (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img
                      alt={room.name}
                      className="w-[120px] h-[120px] object-cover rounded"
                      src={imageSrc}
                    />
                  ) : (
                    <div className="flex justify-center items-center w-[120px] h-[120px] bg-gray-100 rounded text-gray-500 text-sm">
                      No Image
                    </div>
                  )}
                </div>
                <div className="flex items-center">
                  <p className="w-32 text-body-m text-text-grey">
                    {tCommon("name")}
                  </p>
                  <div className="text-body-m-bold text-text-black">
                    {room.name || tCommon("notAvailable")}
                  </div>
                </div>
                <div className="flex items-center">
                  <p className="w-32 text-body-m text-text-grey">ID</p>
                  <div className="text-body-m text-text-black">{room.id}</div>
                </div>

                {/* Edit and Delete buttons */}
                <div className="flex justify-end gap-2 pt-2">
                  <PrimaryButton onClick={() => setIsEditModalOpen(true)}>
                    {tCommon("edit")}
                  </PrimaryButton>
                  <DangerDeleteButton onClick={() => setIsDeleteModalOpen(true)}>
                    {tCommon("delete")}
                  </DangerDeleteButton>
                </div>
              </div>
            ) : (
              <div className="text-center text-gray-500 py-8">
                {tCommon("noData")}
              </div>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>

      {/* Edit Modal */}
      {room && (
        <RoomEditModal
          isOpen={isEditModalOpen}
          room={room}
          onClose={() => setIsEditModalOpen(false)}
          onSuccess={handleEditSuccess}
        />
      )}

      {/* Delete Modal */}
      {room && (
        <RoomDeleteModal
          isOpen={isDeleteModalOpen}
          room={room}
          onClose={() => setIsDeleteModalOpen(false)}
          onSuccess={handleDeleteSuccess}
        />
      )}
    </>
  );
}

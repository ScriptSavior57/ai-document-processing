"use client";

import type { RoomExpandResponseType } from "@/types/room-types";

import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Tab, Tabs } from "@heroui/react";

import { GenerationStatusGuard } from "../../generation-status-guard";

import { FileIcon } from "@/components/icons";
import { Heading } from "@/components/common/heading";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { roomService } from "@/lib/services/room-service";
import { jobService } from "@/lib/services/job-service";
import { downloadService } from "@/lib/services/download-service";
import DrawingsByRoomTable from "@/components/tables/drawings-by-room-table";
import FloorsByRoomTable from "@/components/tables/floors-by-room-table";
import EquipmentsByRoomTable from "@/components/tables/equipments-by-room-table";
import LoadingIndicator from "@/components/common/loading-indicator";
import { EditButton, DeleteButton } from "@/components/common/button";
import RoomEditModal from "@/components/modals/edit/RoomEditModal";
import RoomDeleteModal from "@/components/modals/delete/RoomDeleteModal";

interface JobData {
  name: string;
}

const RoomDetailCard: React.FC<{
  room: RoomExpandResponseType | null;
  jobId: string;
  onEditClick: () => void;
  onDeleteClick: () => void;
}> = ({ room, jobId, onEditClick, onDeleteClick }) => {
  // const { t, i18n } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");
  const [imageUrl, setImageUrl] = useState<string | null>(null);

  useEffect(() => {
    if (room?.id && jobId) {
      const fetchThumbnail = async () => {
        try {
          const thumbnailPath = `${jobId}/extracted/rooms/thumbnails/${room.id}.png`;
          const blob = await downloadService.getThumbnailBlob(thumbnailPath);
          const url = URL.createObjectURL(blob);

          setImageUrl(url);
        } catch (error) {
          console.error("Failed to load room thumbnail:", error);
          setImageUrl(null);
        }
      };

      fetchThumbnail();
    }

    return () => {
      if (imageUrl) {
        URL.revokeObjectURL(imageUrl);
      }
    };
  }, [room?.id, jobId]);

  if (!room) {
    return null;
  }

  const { id, name } = room;

  // Detail items for room card
  const getDetailItems = () => {
    const isDummyName = name?.toLowerCase().includes("empty");

    return [
      { label: tCommon("id"), value: id },
      {
        label: tCommon("roomName"),
        value: name,
        isDummy: isDummyName,
      },
    ];
  };

  const detailItems = getDetailItems();

  return (
    <div className="bg-white p-6 rounded-lg w-full mb-8">
      <div className="flex justify-between items-start mb-4">
        <h3 className="text-lg font-semibold text-text-black">
          {tCommon("details")}
        </h3>
        <div className="flex gap-2">
          <EditButton onClick={onEditClick} />
          <DeleteButton onClick={onDeleteClick} />
        </div>
      </div>
      <div className="flex gap-6">
        {/* Left: Thumbnail */}
        <div className="flex-shrink-0">
          <div className="w-[100px] h-auto border border-gray-200 rounded-lg overflow-hidden">
            {imageUrl ? (
              <img
                alt={`${name} thumbnail`}
                className="w-full h-auto object-contain"
                src={imageUrl}
                style={{ maxWidth: "100px" }}
              />
            ) : (
              <div className="w-[100px] h-[75px] bg-gray-100 flex items-center justify-center">
                <span className="text-gray-400">No image</span>
              </div>
            )}
          </div>
        </div>

        {/* Right: Details */}
        <div className="flex-1">
          <div className="space-y-4">
            {detailItems.map((item) => (
              <div key={item.label} className="flex items-center">
                <p className="w-48 text-body-m text-text-grey">{item.label}</p>
                <p
                  className={`text-body-m-bold ${
                    item.isDummy ? "text-gray-500 italic" : "text-text-black"
                  }`}
                >
                  {item.value}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default function RoomDetailPage() {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const { t } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const roomId = params.roomId as string;
  const tabQuery = searchParams.get("tab");

  const [room, setRoom] = useState<RoomExpandResponseType | null>(null);
  const [job, setJob] = useState<JobData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<string>(() => {
    // Available tabs in order: drawing-room, floor-room, equipment-room
    const validTabs = ["drawing-room", "floor-room", "equipment-room"];

    return tabQuery && validTabs.includes(tabQuery) ? tabQuery : "drawing-room"; // Default to first tab
  });

  // Modal states
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      if (!roomId || !jobId) return;

      setLoading(true);
      setError(null);

      try {
        const [roomData, jobData] = await Promise.all([
          roomService.getRoom(roomId),
          jobService.getJob(jobId).catch(() => null),
        ]);

        setRoom(roomData);
        setJob(jobData ? { name: jobData.name || "" } : null);
      } catch (err: any) {
        setError(err.message || "Failed to load room data");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [roomId, jobId]);

  // Edit handlers
  const handleEditClick = () => {
    setIsEditModalOpen(true);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
  };

  const handleEditSuccess = () => {
    // Refresh room data
    const fetchUpdatedRoom = async () => {
      if (!roomId) return;

      try {
        const updatedRoom = await roomService.getRoom(roomId);

        setRoom(updatedRoom);
      } catch (error) {
        console.error("Error refreshing room data:", error);
      }
    };

    fetchUpdatedRoom();
  };

  // Delete handlers
  const handleDeleteClick = () => {
    setIsDeleteModalOpen(true);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
  };

  const handleDeleteSuccess = () => {
    // Redirect to rooms list page after successful deletion
    window.location.href = `/jobs/${jobId}/generations/${generationId}/room`;
  };

  // Loading state
  if (loading) {
    return (
      <div className="p-6">
        <div className="flex justify-center items-center py-20">
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500">{tCommon("loading")}</div>
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (error || !room) {
    return (
      <div className="p-6">
        <div className="flex flex-col items-center justify-center py-20 space-y-4">
          <div className="text-danger text-center">
            <h2 className="text-xl font-semibold">{t("roomNotFound")}</h2>
            <p className="text-sm mt-2">{t("roomNotFoundOrRemoved")}</p>
          </div>
        </div>
      </div>
    );
  }

  const breadcrumbItems = [
    { title: t("jobManagement"), path: "/" },
    {
      title: job?.name || t("loadingJob"),
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
    {
      title: t("roomMaster"),
      path: `/jobs/${jobId}/generations/${generationId}/room`,
    },
    {
      title: room?.name || "room 1",
      path: `/jobs/${jobId}/generations/${generationId}/room/${roomId}`,
    },
  ];

  return (
    <GenerationStatusGuard>
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading
                  icon={<FileIcon className="text-main-primary" />}
                  title={t("jobManagement")}
                />
                <Breadcrumb crumbs={breadcrumbItems} />
              </div>
            </div>

            <RoomDetailCard
              jobId={jobId}
              room={room}
              onDeleteClick={handleDeleteClick}
              onEditClick={handleEditClick}
            />

            <div className="bg-white p-6 rounded-lg">
              <Tabs
                aria-label={t("roomDetailTabs")}
                className="w-full"
                color="default"
                placement="top"
                selectedKey={activeTab}
                onSelectionChange={(key) => {
                  setActiveTab(key as string);
                  // Update URL with tab query while preserving other queries
                  const newSearchParams = new URLSearchParams(searchParams);

                  newSearchParams.set("tab", key as string);
                  router.replace(
                    `${window.location.pathname}?${newSearchParams.toString()}`,
                    { scroll: false },
                  );
                }}
              >
                <Tab key="drawing-room" title={t("roomDiagram")}>
                  <div className="mt-4">
                    <DrawingsByRoomTable
                      generationId={generationId}
                      roomId={roomId}
                    />
                  </div>
                </Tab>
                <Tab key="floor-room" title={t("roomFloor")}>
                  <div className="mt-4">
                    <FloorsByRoomTable
                      generationId={generationId}
                      roomId={roomId}
                    />
                  </div>
                </Tab>
                <Tab key="equipment-room" title={t("roomEquipment")}>
                  <div className="mt-4">
                    <EquipmentsByRoomTable
                      generationId={generationId}
                      roomId={roomId}
                    />
                  </div>
                </Tab>
              </Tabs>
            </div>
          </div>
        </div>
      </div>

      {/* Modals */}
      <RoomEditModal
        isOpen={isEditModalOpen}
        room={room}
        onClose={handleEditModalClose}
        onSuccess={handleEditSuccess}
      />

      <RoomDeleteModal
        isOpen={isDeleteModalOpen}
        room={room}
        onClose={handleDeleteModalClose}
        onSuccess={handleDeleteSuccess}
      />
    </GenerationStatusGuard>
  );
}

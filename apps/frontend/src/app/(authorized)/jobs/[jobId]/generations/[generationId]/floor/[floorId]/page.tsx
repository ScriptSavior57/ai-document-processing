"use client";

import type { FloorExpandedResponseType } from "@/types/floor-types";

import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Tab, Tabs } from "@heroui/react";

import { GenerationStatusGuard } from "../../generation-status-guard";

import { FileIcon } from "@/components/icons";
import { Heading } from "@/components/common/heading";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { floorService } from "@/lib/services/floor-service";
import { jobService } from "@/lib/services/job-service";
import DrawingsByFloorTable from "@/components/tables/drawings-by-floor-table";
import RoomsByFloorTable from "@/components/tables/rooms-by-floor-table";
import LoadingIndicator from "@/components/common/loading-indicator";
import { EditButton, DeleteButton } from "@/components/common/button";
import FloorEditModal from "@/components/modals/edit/FloorEditModal";
import FloorDeleteModal from "@/components/modals/delete/FloorDeleteModal";

interface JobData {
  name: string;
}

const FloorDetailCard: React.FC<{
  floor: FloorExpandedResponseType | null;
  onEditClick: () => void;
  onDeleteClick: () => void;
}> = ({ floor, onEditClick, onDeleteClick }) => {
  // const { t, i18n } = useTranslation("floors");
  const { t: tCommon } = useTranslation("common");

  if (!floor) {
    return null;
  }

  const { id, name } = floor;

  // Detail items for floor card
  const getDetailItems = () => {
    return [
      { label: tCommon("id"), value: id },
      { label: tCommon("floorName"), value: name },
      // TODO: Registration date removed - uncomment below if needed in the future
      // {
      //   label: t("registrationDate", { ns: "floors" }),
      //   value: registrationDate,
      // },
    ];
  };

  const detailItems = getDetailItems();

  return (
    <>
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
        <div className="space-y-4 mb-6">
          {detailItems.map((item) => (
            <div key={item.label} className="flex items-center">
              <p className="w-48 text-body-m text-text-grey">{item.label}</p>
              <p className="text-body-m-bold text-text-black">{item.value}</p>
            </div>
          ))}
        </div>
      </div>
    </>
  );
};

export default function FloorDetailPage() {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const { t } = useTranslation("floors");
  const { t: tCommon } = useTranslation("common");
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const floorId = params.floorId as string;
  const tabQuery = searchParams.get("tab");

  const [floor, setFloor] = useState<FloorExpandedResponseType | null>(null);
  const [job, setJob] = useState<JobData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<string>(() => {
    // Available tabs in order: room-floor, diagram-floor
    const validTabs = ["room-floor", "diagram-floor"];

    return tabQuery && validTabs.includes(tabQuery) ? tabQuery : "room-floor"; // Default to first tab
  });

  // Modal states
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      if (!floorId || !jobId) return;

      setLoading(true);
      setError(null);

      try {
        const [floorData, jobData] = await Promise.all([
          floorService.getFloor(floorId),
          jobService.getJob(jobId).catch(() => null),
        ]);

        setFloor(floorData);
        setJob(jobData ? { name: jobData.name || "" } : null);
      } catch (err: any) {
        setError(err.message || "Failed to load floor data");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [floorId, jobId]);

  // Edit handlers
  const handleEditClick = () => {
    setIsEditModalOpen(true);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
  };

  const handleEditSuccess = () => {
    // Refresh floor data
    const fetchUpdatedFloor = async () => {
      if (!floorId) return;

      try {
        const updatedFloor = await floorService.getFloor(floorId);

        setFloor(updatedFloor);
      } catch (error) {
        console.error("Error refreshing floor data:", error);
      }
    };

    fetchUpdatedFloor();
  };

  // Delete handlers
  const handleDeleteClick = () => {
    setIsDeleteModalOpen(true);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
  };

  const handleDeleteSuccess = () => {
    // Redirect to floors list page after successful deletion
    window.location.href = `/jobs/${jobId}/generations/${generationId}/floor`;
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
  if (error || !floor) {
    return (
      <div className="p-6">
        <div className="flex flex-col items-center justify-center py-20 space-y-4">
          <div className="text-danger text-center">
            <h2 className="text-xl font-semibold">{t("floorNotFound")}</h2>
            <p className="text-sm mt-2">{t("floorNotFoundOrRemoved")}</p>
          </div>
        </div>
      </div>
    );
  }

  const breadcrumbItems = [
    { title: t("jobManagement", { ns: "floors" }), path: "/" },
    {
      title: job?.name || t("loadingJob", { ns: "floors" }),
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
    {
      title: t("floorMaster", { ns: "floors" }),
      path: `/jobs/${jobId}/generations/${generationId}/floor`,
    },
    {
      title: floor?.name || "floor 1",
      path: `/jobs/${jobId}/generations/${generationId}/floor/${floorId}`,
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
                  title={t("jobManagement", { ns: "floors" })}
                />
                <Breadcrumb crumbs={breadcrumbItems} />
              </div>
            </div>

            <FloorDetailCard
              floor={floor}
              onDeleteClick={handleDeleteClick}
              onEditClick={handleEditClick}
            />

            <div className="bg-white p-6 rounded-lg">
              <Tabs
                aria-label={t("floorDetailTabs", { ns: "floors" })}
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
                <Tab key="room-floor" title={t("floorRoom")}>
                  <div className="mt-4">
                    <RoomsByFloorTable
                      floorId={floorId}
                      generationId={generationId}
                    />
                  </div>
                </Tab>
                <Tab key="diagram-floor" title={t("floorDiagram")}>
                  <div className="mt-4">
                    <DrawingsByFloorTable
                      drawingId={undefined}
                      floorId={floorId}
                      generationId={generationId}
                      jobId={jobId}
                    />
                  </div>
                </Tab>
              </Tabs>
            </div>
          </div>
        </div>
      </div>

      {/* Modals */}
      <FloorEditModal
        floor={floor}
        isOpen={isEditModalOpen}
        onClose={handleEditModalClose}
        onSuccess={handleEditSuccess}
      />

      <FloorDeleteModal
        floor={floor}
        isOpen={isDeleteModalOpen}
        onClose={handleDeleteModalClose}
        onSuccess={handleDeleteSuccess}
      />
    </GenerationStatusGuard>
  );
}

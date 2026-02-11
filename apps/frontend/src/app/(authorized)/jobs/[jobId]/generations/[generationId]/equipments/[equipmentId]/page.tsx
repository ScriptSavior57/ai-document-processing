"use client";

import type { EquipmentExpandedResponseType } from "@/types/equipment-types";
import type { JobResponseType } from "@/types/job-types";

import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Tab, Tabs } from "@heroui/react";

import { FileIcon } from "@/components/icons";
import { Heading } from "@/components/common/heading";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { equipmentService } from "@/lib/services/equipment-service";
import { jobService } from "@/lib/services/job-service";
import { downloadService } from "@/lib/services/download-service";
import EquipmentDrawingTable from "@/components/tables/equipment-drawing-table";
import EquipmentFigureTable from "@/components/tables/equipment-table-figure-table";
import EquipmentRoomTable from "@/components/tables/equipment-room-table";
import LoadingIndicator from "@/components/common/loading-indicator";
import { EditButton, DeleteButton } from "@/components/common/button";
import EquipmentEditModal from "@/components/modals/edit/EquipmentEditModal";
import EquipmentDeleteModal from "@/components/modals/delete/EquipmentDeleteModal";

const EquipmentDetailCard: React.FC<{
  equipment: EquipmentExpandedResponseType | null;
  jobId: string;
  onEditClick: () => void;
  onDeleteClick: () => void;
}> = ({ equipment, jobId, onEditClick, onDeleteClick }) => {
  const { t } = useTranslation("equipments");
  const { t: tCommon } = useTranslation("common");
  const [imageUrl, setImageUrl] = useState<string | null>(null);

  useEffect(() => {
    if (equipment?.id && jobId) {
      // Use a small delay to defer thumbnail loading after initial render
      const timer = setTimeout(() => {
        const fetchThumbnail = async () => {
          try {
            const thumbnailPath = `${jobId}/extracted/equipments/thumbnails/${equipment.id}.png`;
            const blob = await downloadService.getThumbnailBlob(thumbnailPath);
            const url = URL.createObjectURL(blob);

            setImageUrl(url);
          } catch (error) {
            console.error("Failed to load equipment thumbnail:", error);
            setImageUrl(null);
          }
        };

        fetchThumbnail();
      }, 100);

      return () => {
        clearTimeout(timer);
        if (imageUrl) {
          URL.revokeObjectURL(imageUrl);
        }
      };
    }

    return () => {
      if (imageUrl) {
        URL.revokeObjectURL(imageUrl);
      }
    };
  }, [equipment?.id, jobId]);

  if (!equipment) {
    return null;
  }

  const { id, name, code, extractedType, uploadedDrawingType } = equipment;

  // Detail items for equipment card (removed createdAt and status)
  const getDetailItems = () => {
    const isDummyName = name?.toLowerCase().includes("dummy");

    return [
      { label: tCommon("id"), value: id },
      {
        label: t("equipmentName"),
        value: name,
        isDummy: isDummyName,
      },
      { label: t("equipmentCode"), value: code || tCommon("unknown") },
      {
        label: t("extractedEquipmentType"),
        value: extractedType || uploadedDrawingType || "N/A",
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
        {/* Left side: Thumbnail */}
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

        {/* Right side: Details */}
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

export default function EquipmentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const { t } = useTranslation("equipments");
  const { t: tNav } = useTranslation("navigation");
  const { t: tCommon } = useTranslation("common");
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const equipmentId = params.equipmentId as string;
  const tabQuery = searchParams.get("tab");

  const [equipment, setEquipment] =
    useState<EquipmentExpandedResponseType | null>(null);
  const [job, setJob] = useState<JobResponseType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<string>(() => {
    // Available tabs in order: equipment-drawing, equipment-figure, equipment-room
    const validTabs = [
      "equipment-drawing",
      "equipment-figure",
      "equipment-room",
    ];

    return tabQuery && validTabs.includes(tabQuery)
      ? tabQuery
      : "equipment-drawing"; // Default to first tab
  });

  // Modal states
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      if (!equipmentId || !jobId) return;

      setLoading(true);
      setError(null);

      try {
        const [equipmentData, jobData] = await Promise.all([
          equipmentService.getEquipment(equipmentId),
          jobService.getJob(jobId).catch(() => null),
        ]);

        setEquipment(equipmentData);
        setJob(jobData);
      } catch (err: any) {
        setError(err.message || "Failed to load equipment data");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [equipmentId, jobId]);

  // Edit handlers
  const handleEditClick = () => {
    setIsEditModalOpen(true);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
  };

  const handleEditSuccess = () => {
    // Refresh equipment data
    const fetchUpdatedEquipment = async () => {
      if (!equipmentId) return;

      try {
        const updatedEquipment =
          await equipmentService.getEquipment(equipmentId);

        setEquipment(updatedEquipment);
      } catch (error) {
        console.error("Error refreshing equipment data:", error);
      }
    };

    fetchUpdatedEquipment();
  };

  // Delete handlers
  const handleDeleteClick = () => {
    setIsDeleteModalOpen(true);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
  };

  const handleDeleteSuccess = () => {
    // Redirect to equipments list page after successful deletion
    window.location.href = `/jobs/${jobId}/generations/${generationId}/equipments`;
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
  if (error || !equipment) {
    return (
      <div className="p-6">
        <div className="flex flex-col items-center justify-center py-20 space-y-4">
          <div className="text-danger text-center">
            <h2 className="text-xl font-semibold">{t("equipmentNotFound")}</h2>
            <p className="text-sm mt-2">{t("equipmentNotFoundOrRemoved")}</p>
          </div>
        </div>
      </div>
    );
  }

  const breadcrumbItems = [
    { title: tNav("jobManagement"), path: "/" },
    {
      title: job?.name || t("loadingJob"),
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
    {
      title: t("equipmentList"),
      path: `/jobs/${jobId}/generations/${generationId}/equipments`,
    },
    {
      title: equipment?.name || "equipment01",
      path: `/jobs/${jobId}/generations/${generationId}/equipments/${equipmentId}`,
    },
  ];

  return (
    <div className="p-6">
      <div className="h-full w-full">
        <div className="flex flex-col h-full">
          <div className="flex justify-between items-center mb-6">
            <div className="flex flex-col gap-y-2">
              <Heading
                icon={<FileIcon className="text-main-primary" />}
                title={tNav("jobManagement")}
              />
              <Breadcrumb crumbs={breadcrumbItems} />
            </div>
          </div>

          <EquipmentDetailCard
            equipment={equipment}
            jobId={jobId}
            onDeleteClick={handleDeleteClick}
            onEditClick={handleEditClick}
          />

          <div className="bg-white p-6 rounded-lg">
            <Tabs
              aria-label={t("equipmentDetailTabs")}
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
              <Tab key="equipment-drawing" title={t("equipmentDiagram")}>
                <div className="mt-4">
                  <EquipmentDrawingTable
                    equipmentId={equipmentId}
                    generationId={generationId}
                  />
                </div>
              </Tab>
              <Tab key="equipment-figure" title={t("equipmentTableFigure")}>
                <div className="mt-4">
                  <EquipmentFigureTable
                    equipmentId={equipmentId}
                    generationId={generationId}
                  />
                </div>
              </Tab>
              <Tab key="equipment-room" title={t("equipmentRoom")}>
                <div className="mt-4">
                  <EquipmentRoomTable
                    equipmentId={equipmentId}
                    generationId={generationId}
                  />
                </div>
              </Tab>
            </Tabs>
          </div>
        </div>
      </div>

      {/* Modals */}
      <EquipmentEditModal
        equipment={equipment}
        isOpen={isEditModalOpen}
        onClose={handleEditModalClose}
        onSuccess={handleEditSuccess}
      />

      <EquipmentDeleteModal
        equipment={equipment}
        isOpen={isDeleteModalOpen}
        onClose={handleDeleteModalClose}
        onSuccess={handleDeleteSuccess}
      />
    </div>
  );
}

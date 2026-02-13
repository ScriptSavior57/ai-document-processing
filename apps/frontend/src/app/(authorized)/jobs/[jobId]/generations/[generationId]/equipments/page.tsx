"use client";

import type { EquipmentResponseType } from "@/types/equipment-types";

import React, { useContext, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useTranslation } from "react-i18next";

import { GenerationStatusGuard } from "../generation-status-guard";

import EquipmentContext from "./equipment-context";

import { FileIcon } from "@/components/icons";
import EquipmentRegisterModal from "@/components/modals/create/EquipmentRegisterModal";
import EquipmentEditModal from "@/components/modals/edit/EquipmentEditModal";
import EquipmentDeleteModal from "@/components/modals/delete/EquipmentDeleteModal";
import { Heading } from "@/components/common/heading";
import { TableWithControls } from "@/components/common/custom-heroui/custom-table-with-controls";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import IdWithTooltip from "@/components/common/IdWithTooltip";
import { jobService } from "@/lib/services/job-service";
import LoadingIndicator from "@/components/common/loading-indicator";

type Item = {
  id: string;
  [key: string]: any;
};

export default function EquipmentListPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const { t } = useTranslation("equipments");
  const { t: tCommon } = useTranslation("common");
  const { t: tJob } = useTranslation("jobs");

  const {
    equipments,
    loadingEquipments,
    page,
    setPage,
    countPerPage,
    setCountPerPage,
    totalCount,
    setSearch,
    fetchEquipments,
    currentJobId,
    setCurrentJobId,
    hasFetched,
  } = useContext(EquipmentContext);

  const [isRegisterModalOpen, setIsRegisterModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedEquipment, setSelectedEquipment] =
    useState<EquipmentResponseType | null>(null);
  const [job, setJob] = useState({
    id: "",
    name: "",
    builtYear: "",
    summary: "",
    status: "",
    description: "",
  });

  // Breadcrumb configuration
  const equipmentListCrumbs = [
    { title: tJob("jobManagement"), path: "/" },
    { title: job.name, path: `/jobs/${jobId}/generations/${generationId}` },
    {
      title: t("equipmentList"),
      path: `/jobs/${jobId}/generations/${generationId}/equipments`,
    },
  ];

  useEffect(() => {
    if (jobId && jobId !== currentJobId) {
      setCurrentJobId(jobId);
    }
  }, [jobId, currentJobId, setCurrentJobId]);

  useEffect(() => {
    if (typeof jobId === "string" && jobId) {
      jobService.getJob(jobId).then((job) => {
        setJob({
          id: job.id ?? "",
          name: job.name ?? "",
          builtYear: job.yearBuilt?.toString() ?? "",
          status: job.status ?? "",
          summary: "",
          description: job.description ?? "",
        });
      });
    }
  }, [jobId]);

  // const handleCreateClick = () => {
  //   setIsRegisterModalOpen(true);
  // };

  const handleRegisterSuccess = () => {
    if (currentJobId) {
      fetchEquipments(currentJobId);
    }
    setIsRegisterModalOpen(false);
  };

  // const handleEditClick = (equipment: EquipmentResponseType) => {
  //   setSelectedEquipment(equipment);
  //   setIsEditModalOpen(true);
  // };

  const handleEditSuccess = () => {
    if (currentJobId) {
      fetchEquipments(currentJobId);
    }
    setSelectedEquipment(null);
    setIsEditModalOpen(false);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
    setSelectedEquipment(null);
  };

  // const handleDeleteClick = (equipment: EquipmentResponseType) => {
  //   setSelectedEquipment(equipment);
  //   setIsDeleteModalOpen(true);
  // };

  const handleDeleteSuccess = () => {
    if (currentJobId) {
      fetchEquipments(currentJobId);
    }
    setSelectedEquipment(null);
    setIsDeleteModalOpen(false);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
    setSelectedEquipment(null);
  };

  const handleRowClick = (item: Item, event: React.MouseEvent) => {
    const target = event.target as HTMLElement;
    const isActionButton = target.closest("button");

    if (!isActionButton) {
      router.push(
        `/jobs/${jobId}/generations/${generationId}/equipments/${item.id}`,
      );
    }
  };

  const handleSearchChange = (searchValue: string) => {
    setSearch(searchValue);
    setPage(1);
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
  };

  const handleItemsPerPageChange = (itemsPerPageValue: string) => {
    setCountPerPage(parseInt(itemsPerPageValue, 10));
    setPage(1);
  };

  const formatDate = (dateString: string) => {
    if (!dateString) return "-";
    try {
      const date = new Date(dateString);
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, "0");
      const day = String(date.getDate()).padStart(2, "0");
      const hours = String(date.getHours()).padStart(2, "0");
      const minutes = String(date.getMinutes()).padStart(2, "0");
      const seconds = String(date.getSeconds()).padStart(2, "0");

      return `${year}/${month}/${day} ${hours}:${minutes}:${seconds}`;
    } catch {
      return tCommon("invalidDate");
    }
  };

  // Prepare table data
  const tableItems = equipments
    .filter(
      (equipment: EquipmentResponseType) => equipment && !equipment.deletedAt,
    )
    .map((equipment: EquipmentResponseType) => ({
      id: equipment.id || "",
      name: equipment.name || " - ",
      code: equipment.code || tCommon("unknown"),
      status: equipment.status || "Available",
      registrationDate: equipment.createdAt
        ? formatDate(equipment.createdAt)
        : "-",
      originalEquipment: equipment,
    }));

  // Define table columns
  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      sortable: false,
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "name",
      label: t("equipmentName"),
      sortable: false,
      renderCell: (item: any) => {
        const isDummy = item.name?.toLowerCase().includes("dummy");

        return (
          <button
            className={`underline cursor-pointer hover:text-blue-800 text-left ${
              isDummy ? "text-gray-500 italic" : "text-main-primary"
            }`}
            onClick={() =>
              router.push(
                `/jobs/${jobId}/generations/${generationId}/equipments/${item.id}`,
              )
            }
          >
            {item.name}
          </button>
        );
      },
    },
    {
      key: "code",
      label: t("equipmentCode"),
      sortable: false,
    },
  ];

  return (
    <GenerationStatusGuard>
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading icon={<FileIcon />} title={tJob("jobManagement")} />
                <Breadcrumb crumbs={equipmentListCrumbs} />
              </div>
              {/* TODO: Uncomment below if create functionality is needed in the future */}
              {/* <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("createEquipment")}
              </PrimaryButton> */}
            </div>

            {loadingEquipments && !hasFetched && equipments.length === 0 ? (
              <div className="flex justify-center items-center py-20">
                <div className="flex flex-col items-center space-y-4">
                  <LoadingIndicator size="lg" />
                  <div className="text-gray-500">{tCommon("loading")}</div>
                </div>
              </div>
            ) : (
              <TableWithControls
                columns={columns}
                countPerPage={countPerPage}
                items={tableItems}
                loading={loadingEquipments}
                page={page}
                totalCount={totalCount}
                onItemsPerPageChange={handleItemsPerPageChange}
                onPageChange={handlePageChange}
                onRowClick={handleRowClick}
                onSearchChange={handleSearchChange}
              />
            )}
          </div>
        </div>

        {isRegisterModalOpen && (
          <EquipmentRegisterModal
            isOpen={isRegisterModalOpen}
            jobId={jobId}
            onClose={() => setIsRegisterModalOpen(false)}
            onSuccess={handleRegisterSuccess}
          />
        )}

        {isEditModalOpen && selectedEquipment && (
          <EquipmentEditModal
            equipment={selectedEquipment}
            isOpen={isEditModalOpen}
            onClose={handleEditModalClose}
            onSuccess={handleEditSuccess}
          />
        )}

        {isDeleteModalOpen && selectedEquipment && (
          <EquipmentDeleteModal
            equipment={selectedEquipment}
            isOpen={isDeleteModalOpen}
            onClose={handleDeleteModalClose}
            onSuccess={handleDeleteSuccess}
          />
        )}
      </div>
    </GenerationStatusGuard>
  );
}

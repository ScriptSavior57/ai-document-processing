"use client";

import React, { useEffect, useState, useContext } from "react";
import { useTranslation } from "react-i18next";
import { useParams } from "next/navigation";
import { addToast } from "@heroui/react";

import { GenerationStatusGuard } from "../generation-status-guard";

import { FloorContext } from "./floor-context";

import { FileIcon } from "@/components/icons";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { TableWithControls } from "@/components/common/custom-heroui";
import IdWithTooltip from "@/components/common/IdWithTooltip";
import FloorEditModal from "@/components/modals/floor-edit-modal";
import FloorDeleteModal from "@/components/modals/floor-delete-modal";
import { FloorCreateRequestType, FloorResponseType } from "@/types/floor-types";
import { JobResponseType } from "@/types/job-types";
import { floorService } from "@/lib/services/floor-service";
import { jobService } from "@/lib/services/job-service";
import { Heading } from "@/components/common/heading";
import LoadingIndicator from "@/components/common/loading-indicator";

export default function FloorListPage() {
  const { t } = useTranslation("floors");
  const { t: tCommon } = useTranslation("common");
  const { t: tNav } = useTranslation("navigation");
  const params = useParams();
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;

  // Use FloorContext for pagination, search, and data
  const {
    floors,
    loadingFloors,
    page,
    setPage,
    countPerPage,
    setCountPerPage,
    totalCount,
    setSearch,
    setJobId,
    fetchFloors,
    hasFetched,
  } = useContext(FloorContext);

  const [modalOpen, setModalOpen] = useState(false);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [activeRow, setActiveRow] = useState<FloorResponseType | null>(null);
  const [floorToDelete, setFloorToDelete] = useState<FloorResponseType | null>(
    null,
  );
  const [job, setJob] = useState<JobResponseType | null>(null);

  // Breadcrumb configuration
  const breadcrumbs = [
    { title: tNav("jobManagement"), path: "/" },
    {
      title: job?.name || t("loadingJob"),
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
    {
      title: t("floorManagement"),
      path: `/jobs/${jobId}/generations/${generationId}/floor`,
    },
  ];

  // const handleEdit = (row: FloorResponseType) => {
  //   setActiveRow(row);
  //   setModalOpen(true);
  // };

  // const handleDelete = (row: FloorResponseType) => {
  //   setFloorToDelete(row);
  //   setDeleteModalOpen(true);
  // };

  const confirmDelete = () => {
    if (floorToDelete) {
      floorService
        .deleteFloor(floorToDelete.id)
        .then(() => {
          fetchFloors();
          addToast({
            color: "success",
            title: tCommon("success"),
            description: tCommon("deleteSuccess"),
          });
        })
        .catch(() => {
          addToast({
            color: "danger",
            title: tCommon("error"),
            description: tCommon("deleteFailed"),
          });
        });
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

  const handleDeleteModalClose = () => {
    setDeleteModalOpen(false);
    setFloorToDelete(null);
  };

  // const handleCreateClick = () => {
  //   setActiveRow(null);
  //   setModalOpen(true);
  // };

  const formatDate = (dateString: string | undefined) => {
    if (!dateString) return "2000/12/31 00:00:00";
    try {
      return new Date(dateString)
        .toLocaleString("ja-JP", {
          year: "numeric",
          month: "2-digit",
          day: "2-digit",
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
        })
        .replace(/\//g, "/");
    } catch {
      return "2000/12/31 00:00:00";
    }
  };

  // Transform floors data for the table
  const tableItems = floors.map((floor, _index) => ({
    id: floor.id,
    name: floor.name,
    registeredTime: floor.createdAt ? formatDate(floor.createdAt) : "-",
    updatedTime: floor.updatedAt ? formatDate(floor.updatedAt) : "-",
    originalFloor: floor,
  }));

  // Define table columns matching the design
  const tableColumns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "50%",
      sortable: false,
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "name",
      label: tCommon("floorName"),
      width: "50%",
      sortable: false,
      href: `/jobs/${jobId}/generations/${generationId}/floor/[id]`,
      renderCell: (item: any) => {
        const isDummy = item.name?.toLowerCase().includes("dummy");

        return (
          <span
            className={`underline ${isDummy ? "text-gray-500 italic" : ""}`}
          >
            {item.name}
          </span>
        );
      },
    },
    // TODO: Registration date column removed - uncomment below if needed in the future
    // {
    //   key: "registeredTime",
    //   label: t("registrationDate", { ns: "common" }),
    //   width: "20%",
    //   sortable: true,
    //   renderCell: (item: any) => (
    //     <span className="text-gray-900 text-sm">
    //       {new Date(formatDate(item.registeredTime) + " UTC").toLocaleString()}
    //     </span>
    //   ),
    // },
    // TODO: Actions column removed - uncomment below if needed in the future
    // {
    //   key: "action",
    //   label: t("action", { ns: "common" }),
    //   width: "20%",
    //   renderCell: (item: any) => (
    //     <div className="flex space-x-2">
    //       <EditButton onClick={() => handleEdit(item.originalFloor)} />
    //       <DeleteButton onClick={() => handleDelete(item.originalFloor)} />
    //     </div>
    //   ),
    // },
  ];

  const saveData = (formData: FloorCreateRequestType) => {
    floorService
      .saveFloor({ ...formData, jobId }, activeRow?.id || "")
      .then(() => {
        fetchFloors(); // Reload data after successful save
        addToast({
          color: "success",
          title: tCommon("success"),
          description: activeRow
            ? tCommon("updateSuccess")
            : tCommon("createSuccess"),
        });
        setModalOpen(false);
        setActiveRow(null);
      })
      .catch(() => {
        addToast({
          color: "danger",
          title: tCommon("error"),
          description: activeRow
            ? tCommon("updateFailed")
            : tCommon("createFailed"),
        });
      });
  };

  // Load job data for breadcrumb and set jobId in context
  useEffect(() => {
    if (jobId) {
      setJobId(jobId);
      jobService
        .getJob(jobId)
        .then((jobData) => {
          setJob(jobData);
        })
        .catch((err) => console.error("Failed to fetch job", err));
    }
  }, [jobId, setJobId]);

  return (
    <GenerationStatusGuard>
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading icon={<FileIcon />} title={tNav("jobManagement")} />
                <Breadcrumb crumbs={breadcrumbs} />
              </div>
              {/* TODO: Create button commented out - uncomment below if needed in the future */}
              {/* <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("createFloor")}
              </PrimaryButton> */}
            </div>
          </div>
        </div>

        {loadingFloors && !hasFetched && floors.length === 0 ? (
          <div className="flex justify-center items-center py-20">
            <div className="flex flex-col items-center space-y-4">
              <LoadingIndicator size="lg" />
              <div className="text-gray-500">{tCommon("loading")}</div>
            </div>
          </div>
        ) : (
          <TableWithControls
            columns={tableColumns}
            countPerPage={countPerPage}
            items={tableItems}
            loading={loadingFloors}
            page={page}
            totalCount={totalCount}
            onItemsPerPageChange={handleItemsPerPageChange}
            onPageChange={handlePageChange}
            onSearchChange={handleSearchChange}
          />
        )}

        <FloorEditModal
          floor={activeRow}
          isOpen={modalOpen}
          jobId={jobId}
          onClose={() => setModalOpen(false)}
          onSave={(floorData: FloorCreateRequestType) => saveData(floorData)}
        />

        <FloorDeleteModal
          floor={floorToDelete || undefined}
          open={deleteModalOpen}
          onClose={handleDeleteModalClose}
          onConfirm={confirmDelete}
        />
      </div>
    </GenerationStatusGuard>
  );
}

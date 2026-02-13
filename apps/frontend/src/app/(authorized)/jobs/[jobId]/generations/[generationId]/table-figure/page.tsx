"use client";

import type { TableFigureResponseType } from "@/types/table-figure-types";
import type { JobResponseType } from "@/types/job-types";

import React, { useContext, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useTranslation } from "react-i18next";

import { GenerationStatusGuard } from "../generation-status-guard";

import TableFigureContext from "./table-figure-context";

import { getExtractedTableTypeLabel } from "@/types/table-figure-types";
import { TableWithControls } from "@/components/common/custom-heroui";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { Heading } from "@/components/common/heading";
import { FileIcon } from "@/components/icons";
import IdWithTooltip from "@/components/common/IdWithTooltip";
import TableFigureRegisterModal from "@/components/modals/create/TableFigureRegisterModal";
import TableFigureEditModal from "@/components/modals/edit/TableFigureEditModal";
import TableFigureDeleteModal from "@/components/modals/delete/TableFigureDeleteModal";
import { jobService } from "@/lib/services/job-service";
import LoadingIndicator from "@/components/common/loading-indicator";

export default function TableFigureListPage() {
  const { t } = useTranslation("figures");
  const { t: tCommon } = useTranslation("common");
  const { t: tJob } = useTranslation("jobs");

  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;

  const {
    figures: tableFigures,
    fetchFigures: fetchTableFigures,
    currentJobId,
    setCurrentJobId,
    setCountPerPage,
    setSearch,
    setPage,
    page,
    countPerPage,
    totalCount,
    loadingFigures: loadingTableFigures,
    hasFetched,
  } = useContext(TableFigureContext);

  const [hasError] = useState(false);
  const [isRegisterModalOpen, setIsRegisterModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedTableFigure, setSelectedTableFigure] =
    useState<TableFigureResponseType | null>(null);
  const [jobData, setJobData] = useState<JobResponseType | null>(null);
  const [loadingJob, setLoadingJob] = useState(false);

  // Fetch job details
  useEffect(() => {
    const fetchJobDetails = async () => {
      if (!jobId) return;

      setLoadingJob(true);
      try {
        const job = await jobService.getJob(jobId);

        setJobData(job);
      } catch {
      } finally {
        setLoadingJob(false);
      }
    };

    fetchJobDetails();
  }, [jobId]);

  // Dynamic breadcrumb configuration
  const dynamicBreadcrumbs = (jobName: string) => [
    { title: tJob("jobManagement"), path: "/" },
    { title: jobName, path: `/jobs/${jobId}/generations/${generationId}` },
    {
      title: t("tableFigureMaster"),
      path: `/jobs/${jobId}/generations/${generationId}/table-figure`,
    },
  ];

  // Use real job name if available, otherwise use placeholder
  const jobName = jobData?.name || `Job ${jobId}`;
  const breadcrumbItems = dynamicBreadcrumbs(jobName);

  // Table columns configuration
  const tableColumns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "25%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "name",
      label: tCommon("tableName"),
      sortable: false,
      width: "37.5%",
      renderCell: (item: any) => {
        const isDummy = item.name?.toLowerCase().includes("dummy");

        return (
          <button
            className={`underline cursor-pointer hover:text-blue-800 text-left ${
              isDummy ? "text-gray-500 italic" : "text-main-primary"
            }`}
            type="button"
            onClick={() =>
              router.push(
                `/jobs/${jobId}/generations/${generationId}/table-figure/${item.tableFigureData.id}`,
              )
            }
          >
            {item.name || "—"}
          </button>
        );
      },
    },
    {
      key: "extractedType",
      label: tCommon("extractedTableType"),
      width: "37.5%",
      renderCell: (item: any) => (
        <div className="hidden md:block">
          <span className="px-2 py-1 text-xs rounded-full bg-primary-100 text-primary-800">
            {getTypeLabel(item.tableFigureData.extractedType ?? "")}
          </span>
        </div>
      ),
    },
    // TODO: Created date column removed - uncomment below if needed in the future
    // {
    //   key: "createdAt",
    //   label: tCommon("createdAt"),
    //   width: "20%",
    //   sortable: true,
    //   renderCell: (item: any) => (
    //     <div className="hidden lg:block">
    //       <span className="text-sm whitespace-nowrap text-text-grey">
    //         {new Date(formatDate(item.createdAt) + " UTC").toLocaleString()}
    //       </span>
    //     </div>
    //   ),
    // },
    // TODO: Actions column removed - uncomment below if needed in the future
    // {
    //   key: "actions",
    //   label: tCommon("actions"),
    //   width: "20%",
    //   renderCell: (item: any) => (
    //     <div className="flex space-x-2">
    //       <EditButton onClick={() => handleEditClick(item.tableFigureData)} />
    //       <DeleteButton onClick={() => handleDeleteClick(item.tableFigureData)} />
    //     </div>
    //   ),
    // },
  ];

  useEffect(() => {
    if (jobId && jobId !== currentJobId) {
      setCurrentJobId(jobId);
    }
  }, [jobId, currentJobId, setCurrentJobId]);

  // const handleCreateClick = () => {
  //   setIsRegisterModalOpen(true);
  // };

  const handleRegisterSuccess = () => {
    fetchTableFigures(jobId);
  };

  const handleEditSuccess = () => {
    fetchTableFigures(jobId);
    setSelectedTableFigure(null);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
    setSelectedTableFigure(null);
  };

  // const handleEditClick = (figure: TableFigureResponseType) => {
  //   setSelectedFigure(figure);
  //   setIsEditModalOpen(true);
  // };

  // const handleDeleteClick = (figure: TableFigureResponseType) => {
  //   setSelectedFigure(figure);
  //   setIsDeleteModalOpen(true);
  // };

  const handleDeleteSuccess = () => {
    fetchTableFigures(jobId);
    setSelectedTableFigure(null);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
    setSelectedTableFigure(null);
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

  const getTypeLabel = (type: string) => {
    return getExtractedTableTypeLabel(type, t);
  };

  // Prepare table items using real figure data
  const tableItems = (tableFigures || [])
    .filter(
      (tableFigure: TableFigureResponseType) =>
        tableFigure !== null &&
        tableFigure !== undefined &&
        !tableFigure.deletedAt,
    )
    .map((tableFigure: TableFigureResponseType) => ({
      id: tableFigure.id,
      name: tableFigure.name || "—",
      extractedType: getTypeLabel(tableFigure.extractedType ?? ""),
      createdAt: tableFigure.createdAt
        ? formatDate(tableFigure.createdAt)
        : "-",
      // Store the full table figure object for actions under a different key
      tableFigureData: tableFigure,
    }));

  const handleSearchChange = (value: string) => {
    setSearch(value);
    setPage(1); // Reset to first page when searching
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
  };

  const handleItemsPerPageChange = (value: string) => {
    setCountPerPage(parseInt(value, 10));
    setPage(1); // Reset to first page when changing items per page
  };

  return (
    <GenerationStatusGuard>
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading
                  icon={<FileIcon className="text-main-primary" />}
                  title={
                    loadingJob ? tCommon("loading") : tJob("jobManagement")
                  }
                />
                <Breadcrumb crumbs={breadcrumbItems} />
              </div>
              {/* TODO: Create button commented out - uncomment below if needed in the future */}
              {/* <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("createTableFigure")}
              </PrimaryButton> */}
            </div>
          </div>
        </div>

        {/* Error Display */}
        {hasError && (
          <div className="p-4 bg-danger-50 border border-danger-200 rounded-lg text-danger-700 mb-6">
            <p className="text-sm">
              <strong>{tCommon("error")}:</strong> {t("loadingError")}
            </p>
            <button
              className="mt-2 text-sm font-medium text-danger-700 hover:text-danger-900"
              onClick={() => fetchTableFigures(jobId)}
            >
              {t("tryAgain")}
            </button>
          </div>
        )}

        {/* Loading State */}
        {loadingTableFigures && !hasFetched && tableFigures.length === 0 ? (
          <div className="flex justify-center items-center py-8">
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
            loading={loadingTableFigures}
            page={page}
            totalCount={totalCount}
            onItemsPerPageChange={handleItemsPerPageChange}
            onPageChange={handlePageChange}
            onSearchChange={handleSearchChange}
          />
        )}

        {/* Modals */}
        <TableFigureRegisterModal
          isOpen={isRegisterModalOpen}
          jobId={jobId}
          onClose={() => setIsRegisterModalOpen(false)}
          onSuccess={handleRegisterSuccess}
        />

        <TableFigureEditModal
          figure={selectedTableFigure}
          isOpen={isEditModalOpen}
          onClose={handleEditModalClose}
          onSuccess={handleEditSuccess}
        />

        <TableFigureDeleteModal
          figure={selectedTableFigure}
          isOpen={isDeleteModalOpen}
          onClose={handleDeleteModalClose}
          onSuccess={handleDeleteSuccess}
        />
      </div>
    </GenerationStatusGuard>
  );
}

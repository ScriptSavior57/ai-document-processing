"use client";

import type { DrawingResponseType } from "@/types/drawing-types";
import type { JobResponseType } from "@/types/job-types";

import React, { useContext, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useTranslation } from "react-i18next";

import { GenerationStatusGuard } from "../generation-status-guard";

import DrawingContext from "./drawing-context";

import { getExtractedDrawingTypeLabel } from "@/types/drawing-types";
import { TableWithControls } from "@/components/common/custom-heroui";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { Heading } from "@/components/common/heading";
import { FileIcon } from "@/components/icons";
import DrawingRegisterModal from "@/components/modals/create/DrawingRegisterModal";
import DrawingEditModal from "@/components/modals/edit/DrawingEditModal";
import DrawingDeleteModal from "@/components/modals/delete/DrawingDeleteModal";
import { jobService } from "@/lib/services/job-service";
import IdWithTooltip from "@/components/common/IdWithTooltip";
import LoadingIndicator from "@/components/common/loading-indicator";

// Define the table item type
type TableItemType = {
  id: string;
  name: string;
  sourceFileName: string;
  page: string | number;
  extractedType: string;
  originalDiagram: DrawingResponseType;
};

export default function DiagramListPage() {
  const { t } = useTranslation("diagrams");
  const { t: tCommon } = useTranslation("common");
  const { t: tJob } = useTranslation("jobs");

  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;

  const {
    drawings,
    loadingDrawings,
    page,
    setPage,
    countPerPage,
    setCountPerPage,
    totalCount,
    setSearch,
    fetchDrawings,
    currentJobId,
    setCurrentJobId,
    hasFetched,
  } = useContext(DrawingContext);

  const [isRegisterModalOpen, setIsRegisterModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedDiagram, setSelectedDiagram] =
    useState<DrawingResponseType | null>(null);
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
      title: t("drawingMaster"),
      path: `/jobs/${jobId}/generations/${generationId}/drawing`,
    },
  ];

  // Use real job name if available, otherwise use placeholder
  const jobName = jobData?.name || `Job ${jobId}`;
  const breadcrumbItems = dynamicBreadcrumbs(jobName);

  useEffect(() => {
    if (jobId && jobId !== currentJobId) {
      setCurrentJobId(jobId);
    }
  }, [jobId, currentJobId, setCurrentJobId]);

  // const handleCreateClick = () => {
  //   setIsRegisterModalOpen(true);
  // };

  const handleRegisterSuccess = () => {
    fetchDrawings(jobId);
  };

  const handleEditSuccess = () => {
    fetchDrawings(jobId);
    setSelectedDiagram(null);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
    setSelectedDiagram(null);
  };

  // const handleEditClick = (diagram: DrawingResponseType) => {
  //   setSelectedDiagram(diagram);
  //   setIsEditModalOpen(true);
  // };

  // const handleDeleteClick = (diagram: DrawingResponseType) => {
  //   setSelectedDiagram(diagram);
  //   setIsDeleteModalOpen(true);
  // };

  const handleDeleteSuccess = () => {
    fetchDrawings(jobId);
    setSelectedDiagram(null);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
    setSelectedDiagram(null);
  };

  // const formatDate = (dateString: string | undefined) => {
  //   if (!dateString) return "2000/12/31 00:00:00";
  //   try {
  //     return new Date(dateString)
  //       .toLocaleString("ja-JP", {
  //         year: "numeric",
  //         month: "2-digit",
  //         day: "2-digit",
  //         hour: "2-digit",
  //         minute: "2-digit",
  //         second: "2-digit",
  //       })
  //       .replace(/\//g, "/");
  //   } catch {
  //     return "2000/12/31 00:00:00";
  //   }
  // };

  // Helper function to get translated extracted type label
  const getExtractedTypeLabel = (type: string | null | undefined) => {
    const returnVal = getExtractedDrawingTypeLabel(type, t);

    if (
      returnVal === "—" ||
      returnVal.toLowerCase().includes("dummy") ||
      returnVal.includes("Unknown") ||
      returnVal.includes("Unknown")
    ) {
      return { text: returnVal, isDummy: true };
    }

    return { text: returnVal, isDummy: false };
  };

  // Transform drawings data for the table
  const tableItems: TableItemType[] = drawings
    .filter(
      (diagram: DrawingResponseType) =>
        diagram !== null && diagram !== undefined && !diagram.deletedAt,
    )
    .map((diagram: DrawingResponseType) => {
      console.log("Raw drawing data:", diagram);
      console.log("Drawing extractedType:", diagram.extractedType);

      return {
        id: diagram.id,
        name: diagram.name || "—",
        sourceFileName: diagram.file || "—",
        page: diagram.page || "—",
        extractedType: diagram.extractedType || "—",
        // createdAt: diagram.createdAt ? formatDate(diagram.createdAt) : "-",
        originalDiagram: diagram,
      };
    });

  // Helper function to truncate file name
  const truncateFileName = (fileName: string) => {
    if (fileName.length <= 5) return fileName;

    return fileName.substring(0, 5) + "...";
  };

  // Define table columns matching the design
  const tableColumns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "15%",
      sortable: false,
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "sourceFileName",
      label: t("sourceFileName"),
      width: "15%",
      sortable: false,
      renderCell: (item: any) => (
        <div className="truncate">
          <div title={item.sourceFileName}>
            {truncateFileName(item.sourceFileName)}
          </div>
        </div>
      ),
    },
    {
      key: "page",
      label: t("page"),
      width: "10%",
      sortable: false,
      renderCell: (item: any) => <div>{item.page}</div>,
    },
    {
      key: "name",
      label: tCommon("name"),
      width: "25%",
      sortable: false,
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
                `/jobs/${jobId}/generations/${generationId}/drawing/${item.originalDiagram.id}`,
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
      label: t("extractedType"),
      width: "20%",
      renderCell: (item: any) => {
        const { text, isDummy } = getExtractedTypeLabel(item.extractedType);

        return (
          <div className="hidden md:block">
            <span
              className={`px-2 py-1 text-xs rounded-full ${
                isDummy
                  ? "bg-gray-100 text-gray-800"
                  : "bg-primary-100 text-primary-800"
              }`}
            >
              {text}
            </span>
          </div>
        );
      },
    },
    // Created date column (hidden)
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
    // Actions column (hidden)
    // {
    //   key: "actions",
    //   label: tCommon("actions"),
    //   width: "20%",
    //   renderCell: (item: any) => (
    //     <div className="flex space-x-2">
    //       <EditButton onClick={() => handleEditClick(item.originalDiagram)} />
    //       <DeleteButton
    //         onClick={() => handleDeleteClick(item.originalDiagram)}
    //       />
    //     </div>
    //   ),
    // },
  ];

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

  return (
    <GenerationStatusGuard>
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading
                  icon={<FileIcon />}
                  title={
                    loadingJob ? tCommon("loading") : tJob("jobManagement")
                  }
                />
                <Breadcrumb crumbs={breadcrumbItems} />
              </div>
              {/* 
              <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("createDiagram")}
              </PrimaryButton>
              */}
            </div>
          </div>
        </div>

        {/* Show initial loading state when no drawings are loaded */}
        {loadingDrawings && !hasFetched && drawings.length === 0 ? (
          <div className="flex justify-center items-center py-8">
            <div className="flex flex-col items-center space-y-4">
              <LoadingIndicator size="lg" />
              <div className="text-gray-500 text-lg font-medium">
                {tCommon("loading")}...
              </div>
            </div>
          </div>
        ) : (
          <TableWithControls
            columns={tableColumns}
            countPerPage={countPerPage}
            items={tableItems}
            loading={loadingDrawings}
            page={page}
            totalCount={totalCount}
            onItemsPerPageChange={handleItemsPerPageChange}
            onPageChange={handlePageChange}
            onSearchChange={handleSearchChange}
          />
        )}

        {/* Modals */}
        <DrawingRegisterModal
          isOpen={isRegisterModalOpen}
          jobId={jobId}
          onClose={() => setIsRegisterModalOpen(false)}
          onSuccess={handleRegisterSuccess}
        />

        <DrawingEditModal
          drawing={selectedDiagram}
          isOpen={isEditModalOpen}
          onClose={handleEditModalClose}
          onSuccess={handleEditSuccess}
        />

        <DrawingDeleteModal
          drawing={selectedDiagram}
          isOpen={isDeleteModalOpen}
          onClose={handleDeleteModalClose}
          onSuccess={handleDeleteSuccess}
        />
      </div>
    </GenerationStatusGuard>
  );
}

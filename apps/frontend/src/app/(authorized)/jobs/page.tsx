"use client";

import React, { useState, useContext } from "react";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";
import { useRouter } from "next/navigation";
import { SortDescriptor } from "@heroui/react";

import { JobContext } from "./job-context";

import { useAuth } from "@/app/auth-context";
import { JobFillIcon, PlusIcon, RefreshIcon } from "@/components/icons";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { Heading } from "@/components/common/heading";
import { TableWithControls } from "@/components/common/custom-heroui";
import {
  EditButton,
  DeleteButton,
  PrimaryButton,
} from "@/components/common/button";
import { StatusLabel } from "@/components/common/status-label";
import JobCreateModal from "@/components/modals/create/JobCreateModal";
import JobEditModal from "@/components/modals/edit/JobEditModal";
import JobDeleteModal from "@/components/modals/delete/JobDeleteModal";
import LoadingIndicator from "@/components/common/loading-indicator";
import { ErrorBoundary } from "@/components/common/error-boundary";
import { jobService } from "@/lib/services/job-service";
import {
  JobCreateRequestType,
  JobExpandResponseType,
  JobUpdateRequestType,
  GenerationStatus,
} from "@/types/job-types";

// Custom fallback component for job list errors
const JobListErrorFallback = () => {
  const { t } = useTranslation("common");

  return (
    <div className="flex flex-col items-center justify-center min-h-[400px] p-8 text-center">
      <JobFillIcon className="text-gray-400 mb-4" size={64} />
      <h3 className="text-xl font-semibold text-gray-900 mb-2">
        {t("jobListError.title", "Unable to load jobs")}
      </h3>
      <p className="text-gray-600 mb-6 max-w-md">
        {t(
          "jobListError.description",
          "There was an error loading your jobs. Please try refreshing the page or contact support if the problem persists.",
        )}
      </p>
      <button
        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2"
        onClick={() => window.location.reload()}
      >
        <RefreshIcon size={16} />
        {t("retry", "Retry")}
      </button>
    </div>
  );
};

export default function JobListPage() {
  const { t } = useTranslation(["common", "jobs"]);
  const router = useRouter();
  const { isAdmin } = useAuth();

  // Use JobContext for pagination, search, and data
  const {
    jobs: jobs,
    loadingJobs: loadingJobs,
    page,
    setPage,
    countPerPage,
    setCountPerPage,
    totalCount,
    setSearch,
    searchType,
    setSearchType,
    fetchJobs: fetchJobs,
    hasFetched,
    setSortBy,
  } = useContext(JobContext);

  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [jobToDelete, setJobToDelete] = useState<JobExpandResponseType>();
  const [activeRow, setActiveRow] = useState<JobExpandResponseType | null>(
    null,
  );

  // Enhanced sort state management
  const [sortState, setSortState] = useState<{
    [key: string]: "asc" | "desc" | null;
  }>({
    name: null,
    registeredTime: "desc", // Default sort
    updatedTime: null,
  });

  const [activeSortColumn, setActiveSortColumn] =
    useState<string>("registeredTime");

  // Check if user can create jobs (Administrator)
  const canCreateJob = isAdmin();

  // Breadcrumb configuration
  const breadcrumbs = [
    { title: t("jobManagement", { ns: "jobs" }), path: "/jobs" },
  ];

  const handleEdit = (row: JobExpandResponseType) => {
    setActiveRow(row);
    setEditModalOpen(true);
  };

  const handleDelete = (row: JobExpandResponseType) => {
    setJobToDelete(row);
    setDeleteModalOpen(true);
  };

  const handleDeleteSuccess = () => {
    setJobToDelete(undefined);
    fetchJobs();
    setDeleteModalOpen(false);
  };

  const handleCreateClick = () => {
    if (!canCreateJob) {
      addToast({
        color: "warning",
        title: t("accessDenied", { ns: "common" }),
        description: t("noPermissionToCreate", { ns: "common" }),
      });

      return;
    }
    setCreateModalOpen(true);
  };

  const getGenerationStatusType = (
    status: GenerationStatus,
  ): "error" | "complete" | "processing" | "text-only" => {
    switch (status) {
      case "success":
        return "complete";
      case "running":
        return "processing";
      case "fail":
        return "error";
      case "not_generated":
        return "text-only";
      default:
        return "text-only";
    }
  };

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

  const handleSearchChange = (searchValue: string) => {
    setSearch(searchValue);
  };

  const handleSearchTypeChange = (type: "jobNumber" | "name") => {
    setSearchType(type);
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
  };

  const handleItemsPerPageChange = (itemsPerPageValue: string) => {
    setCountPerPage(parseInt(itemsPerPageValue, 10));
    setPage(1);
  };

  const handleSortChange = (descriptor: SortDescriptor) => {
    if (descriptor.column) {
      const newActiveColumn = descriptor.column.toString();
      // If a new column is clicked, default to 'desc', otherwise toggle the active column
      const newDirection =
        activeSortColumn === newActiveColumn
          ? sortState[newActiveColumn] === "asc"
            ? "desc"
            : "asc"
          : "desc";

      // Update UI state
      setActiveSortColumn(newActiveColumn);
      setSortState({
        ...sortState,
        [newActiveColumn]: newDirection,
      });

      let columnKey: string = newActiveColumn;

      // Map frontend column names to backend column names
      if (newActiveColumn === "registeredTime") {
        columnKey = "created_at";
      } else if (newActiveColumn === "updatedTime") {
        columnKey = "updated_at";
      } else if (newActiveColumn === "name") {
        columnKey = "name";
      }

      // Single column sorting: pass only the clicked column
      const newSortBy = `${columnKey}:${newDirection}`;

      setSortBy(newSortBy);
    } else {
      // Reset to default sort
      setSortState({
        name: null,
        registeredTime: "desc",
        updatedTime: null,
      });
      setActiveSortColumn("registeredTime");
      setSortBy("created_at:desc");
    }
  };

  // Transform jobs data for the table
  const tableItems = jobs.map((job: JobExpandResponseType, _index: number) => ({
    id: job.id,
    jobCode: job.jobCode,
    name: job.name,
    status: job.status,
    // Use generationStatus from job response (backend now includes it)
    generationStatus: job.generationStatus || "not_generated",
    registeredTime: formatDate(job.createdAt),
    updatedTime: formatDate(job.updatedAt),
    originalJob: job,
  }));

  // Define table columns matching the design
  const baseColumns = [
    {
      key: "jobCode",
      label: t("jobCode", { ns: "jobs" }),
      renderCell: (item: any) => (
        <span className="text-gray-900 text-sm">{item.jobCode || "—"}</span>
      ),
    },
    {
      key: "name",
      label: t("name", { ns: "jobs" }),
      sortable: true,
      renderCell: (item: any) => {
        const firstGenerationId =
          item.originalJob.generations &&
          item.originalJob.generations.length > 0
            ? item.originalJob.generations[0].id
            : null;
        const path = firstGenerationId
          ? `/jobs/${item.originalJob.id}/generations/${firstGenerationId}/v3`
          : undefined;

        return (
          <button
            className="text-blue-600 underline cursor-pointer hover:text-blue-800 text-left"
            type="button"
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              if (path) {
                router.push(path);
              } else {
                addToast({
                  title: t("jobNotReady", { ns: "jobs" }),
                  description: t("noGenerationFound", { ns: "jobs" }),
                  color: "warning",
                });
              }
            }}
          >
            {item.name}
          </button>
        );
      },
    },
    {
      key: "generationStatus",
      label: t("generationStatus.label", { ns: "jobs" }),
      renderCell: (item: any) => (
        <StatusLabel
          text={t(`generationStatus.${item.generationStatus}`, {
            ns: "jobs",
          })}
          type={getGenerationStatusType(item.generationStatus)}
        />
      ),
    },
    {
      key: "registeredTime",
      label: t("registrationDate", { ns: "common" }),
      sortable: true,
      renderCell: (item: any) => (
        <span className="text-gray-900 text-sm">
          {new Date(item.registeredTime + " UTC").toLocaleString()}
        </span>
      ),
    },
  ];

  // Add actions column only for managers and admins (not for editors)
  const tableColumns = canCreateJob
    ? [
        ...baseColumns,
        {
          key: "action",
          label: t("action", { ns: "common" }),
          renderCell: (item: any) => (
            <div className="flex space-x-2">
              <EditButton onClick={() => handleEdit(item.originalJob)} />
              <DeleteButton onClick={() => handleDelete(item.originalJob)} />
            </div>
          ),
        },
      ]
    : baseColumns;

  const saveCreateData = async (formData: JobCreateRequestType) => {
    await jobService.createJob({ ...formData });
    addToast({
      color: "success",
      title: t("success", { ns: "common" }),
      description: t("createSuccess", { ns: "common" }),
    });
    await fetchJobs();
    setCreateModalOpen(false);
  };

  const saveEditData = async (formData: JobUpdateRequestType) => {
    if (!activeRow) return;

    await jobService.updateJob(activeRow.id, formData);
    addToast({
      color: "success",
      title: t("success", { ns: "common" }),
      description: t("updateSuccess", { ns: "common" }),
    });
    await fetchJobs();
    setEditModalOpen(false);
    setActiveRow(null);
  };

  // Show loading state for initial load only
  return (
    <ErrorBoundary fallback={<JobListErrorFallback />}>
      <div className="p-6">
        {/* Page Header */}
        <div className="mb-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex flex-col gap-y-2">
              <Heading
                icon={<JobFillIcon className="text-main-primary" size={40} />}
                title={t("jobManagement", { ns: "jobs" })}
              />
              <Breadcrumb crumbs={breadcrumbs} />
            </div>

            {/* Only show create button for Manager and Administrator roles */}
            {canCreateJob && (
              <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("createNewJob", { ns: "jobs" })}
              </PrimaryButton>
            )}
          </div>
        </div>

        {/* Loading State */}
        {loadingJobs && !hasFetched && jobs.length === 0 ? (
          <div className="flex justify-center items-center py-20">
            <div className="flex flex-col items-center space-y-4">
              <LoadingIndicator size="lg" />
              <div className="text-gray-500">
                {t("loading", { ns: "common" })}
              </div>
            </div>
          </div>
        ) : (
          <TableWithControls
            columns={tableColumns}
            countPerPage={countPerPage}
            enableSearchType={true}
            items={tableItems}
            loading={loadingJobs}
            page={page}
            searchType={searchType}
            sortDescriptor={
              activeSortColumn && sortState[activeSortColumn]
                ? {
                    column: activeSortColumn,
                    direction:
                      sortState[activeSortColumn] === "asc"
                        ? "ascending"
                        : "descending",
                  }
                : undefined
            }
            totalCount={totalCount}
            onItemsPerPageChange={handleItemsPerPageChange}
            onPageChange={handlePageChange}
            onSearchChange={handleSearchChange}
            onSearchTypeChange={handleSearchTypeChange}
            onSortChange={handleSortChange}
          />
        )}

        {/* Create Modal */}
        <JobCreateModal
          open={createModalOpen}
          onClose={() => setCreateModalOpen(false)}
          onSubmit={async (formData) => {
            try {
              await saveCreateData(formData);
            } catch (error) {
              console.error("Failed to create job:", error);
              addToast({
                color: "danger",
                title: t("error", { ns: "common" }),
                description: t("createFailed", { ns: "common" }),
              });
            }
          }}
        />

        {/* Edit Modal */}
        <JobEditModal
          jobId={activeRow?.id || null}
          open={editModalOpen}
          onClose={() => {
            setEditModalOpen(false);
            setActiveRow(null);
          }}
          onSubmit={async (formData) => {
            try {
              await saveEditData(formData);
            } catch (error) {
              console.error("Failed to update job:", error);
              addToast({
                color: "danger",
                title: t("error", { ns: "common" }),
                description: t("updateFailed", { ns: "common" }),
              });
            }
          }}
        />

        {/* Delete Modal */}
        <JobDeleteModal
          job={jobToDelete}
          open={deleteModalOpen}
          onClose={() => {
            setDeleteModalOpen(false);
            setJobToDelete(undefined);
          }}
          onConfirm={handleDeleteSuccess}
        />
      </div>
    </ErrorBoundary>
  );
}

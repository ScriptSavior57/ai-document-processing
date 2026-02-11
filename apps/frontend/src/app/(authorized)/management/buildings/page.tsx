"use client";

import React, { useContext, useState, useEffect, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";
import { SortDescriptor } from "@heroui/react";
import debounce from "lodash/debounce";

import BuildingContext from "./building-context";

import IdWithTooltip from "@/components/common/IdWithTooltip";
import {
  BuildingExpandResponseType,
  BuildingCreateRequestType,
  BuildingUpdateRequestType,
} from "@/types/building-types";
import { JobSimpleResponseType } from "@/types/job-types";
import { useAuth } from "@/app/auth-context";
import BuildingEditModal from "@/components/modals/building-edit-modal";
import BuildingDeleteModal from "@/components/modals/building-delete-modal";
import {
  PrimaryButton,
  EditButton,
  DeleteButton,
} from "@/components/common/button";
import { Heading } from "@/components/common/heading";
import { TableWithControls } from "@/components/common/custom-heroui/custom-table-with-controls";
import { BuildingIcon, PlusIcon } from "@/components/icons";
import { buildingService } from "@/lib/services/building-service";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import CustomTooltip from "@/components/common/CustomTooltip";
import LoadingIndicator from "@/components/common/loading-indicator";

export default function BuildingManagementPage() {
  const {
    buildings,
    loadingBuildings,
    page,
    setPage,
    countPerPage,
    setCountPerPage,
    totalCount,
    setSearch,
    fetchBuildings,
    hasFetched,
    setSortBy,
  } = useContext(BuildingContext);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedBuilding, setSelectedBuilding] =
    useState<BuildingExpandResponseType | null>(null);
  const [buildingToDelete, setBuildingToDelete] =
    useState<BuildingExpandResponseType | null>(null);
  const { user } = useAuth();
  const { t } = useTranslation("buildings");
  const { t: tCommon } = useTranslation("common");

  useEffect(() => {
    fetchBuildings();
  }, [fetchBuildings]);

  // Enhanced sort state management like folders page
  const [sortState, setSortState] = useState<{
    [key: string]: "asc" | "desc" | null;
  }>({
    name: null,
    registrationDate: "desc", // Default sort
  });

  const [activeSortColumn, setActiveSortColumn] =
    useState<string>("registrationDate");
  const [expandedRows, setExpandedRows] = useState<Set<string>>(new Set());

  const hasManagerRole =
    user?.role === "MANAGER" || user?.role === "ADMINISTRATOR";

  const buildingManagementCrumbs = [
    { title: t("buildingManagement"), path: "/management/buildings" },
  ];

  const handleCreateClick = () => {
    setSelectedBuilding(null);
    setIsModalOpen(true);
  };

  const handleEditClick = (buildingData: BuildingExpandResponseType) => {
    setSelectedBuilding(buildingData);
    setIsModalOpen(true);
  };

  const handleDeleteClick = (buildingData: BuildingExpandResponseType) => {
    setBuildingToDelete(buildingData);
    setIsDeleteModalOpen(true);
  };

  const handleDeleteSuccess = () => {
    debouncedFetchBuildings();
    setBuildingToDelete(null);
    setIsDeleteModalOpen(false);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
    setBuildingToDelete(null);
  };

  const handleCreateSubmit = async (data: BuildingCreateRequestType) => {
    try {
      await buildingService.createBuilding(data);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("buildingCreatedSuccessfully"),
        color: "success",
      });
      debouncedFetchBuildings();
    } catch (error: any) {
      let errorMessage = t("failedToCreateBuilding");

      if (error.response) {
        if (error.response.status === 401) {
          errorMessage = tCommon("authenticationFailed");
        } else if (error.response.status === 403) {
          errorMessage = tCommon("permissionDenied");
        } else if (error.response.status === 400) {
          const responseData = error.response.data;

          if (responseData?.messages?.length > 0) {
            errorMessage = responseData.messages[0].message || errorMessage;
          }
        } else if (error.response.status === 409) {
          errorMessage = t("buildingExists");
        }
      } else if (error.request) {
        errorMessage = tCommon("networkError");
      }

      addToast({
        timeout: 4000,
        title: tCommon("error"),
        description: errorMessage,
        color: "danger",
      });
    }
  };

  const handleEditSubmit = async (
    data: BuildingUpdateRequestType & { jobIds?: string[] },
  ) => {
    if (!selectedBuilding) return;

    try {
      await buildingService.updateBuilding(selectedBuilding.id, data);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("buildingUpdatedSuccessfully"),
        color: "success",
      });
      debouncedFetchBuildings();
    } catch (error: any) {
      let errorMessage = t("failedToUpdateBuilding");

      if (error.response) {
        if (error.response.status === 401) {
          errorMessage = tCommon("authenticationFailed");
        } else if (error.response.status === 403) {
          errorMessage = tCommon("permissionDenied");
        } else if (error.response.status === 400) {
          const responseData = error.response.data;

          if (responseData?.messages?.length > 0) {
            errorMessage = responseData.messages[0].message || errorMessage;
          }
        } else if (error.response.status === 404) {
          errorMessage = t("buildingNotFound");
        } else if (error.response.status === 409) {
          errorMessage = t("buildingExists");
        }
      } else if (error.request) {
        errorMessage = tCommon("networkError");
      }

      addToast({
        timeout: 4000,
        title: tCommon("error"),
        description: errorMessage,
        color: "danger",
      });
    }
  };

  const handleModalClose = () => {
    setIsModalOpen(false);
    setSelectedBuilding(null);
  };

  const handleModalSubmit = async (
    data: BuildingUpdateRequestType & { jobIds?: string[] },
  ) => {
    if (selectedBuilding) {
      await handleEditSubmit(data);
    } else {
      const createData: BuildingCreateRequestType = {
        name: data.name || "",
        jobIds: data.jobIds || [],
      };

      await handleCreateSubmit(createData);
    }
    handleModalClose();
  };

  const formatDate = (dateString: string) => {
    if (!dateString) return "-";
    const date = new Date(dateString);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    const hours = String(date.getHours()).padStart(2, "0");
    const minutes = String(date.getMinutes()).padStart(2, "0");
    const seconds = String(date.getSeconds()).padStart(2, "0");

    return `${year}/${month}/${day} ${hours}:${minutes}:${seconds}`;
  };

  // Prepare data for TableWithControls
  const tableItems = buildings
    .filter(
      (building: BuildingExpandResponseType) =>
        building && building.deletedAt === null,
    )
    .map((building: BuildingExpandResponseType) => ({
      id: building.id || "",
      name: building.name || "",
      relatedJobs: building.jobs || [],
      registrationDate: building.createdAt
        ? formatDate(building.createdAt)
        : "-",
      originalBuilding: building,
    }));

  const columns = [
    {
      key: "id",
      label: "ID",
      sortable: false,
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    { key: "name", label: t("buildingName"), sortable: true },
    {
      key: "relatedJobs",
      label: tCommon("jobs"),
      sortable: false,
      renderCell: (item: any) => {
        const jobs = item.relatedJobs as JobSimpleResponseType[];
        const buildingId = item.id;
        const isExpanded = expandedRows.has(buildingId);

        if (!jobs || jobs.length === 0) {
          return "—";
        }

        const MAX_CHIPS = 2;
        const MAX_NAME_LENGTH = 10;

        const truncateName = (name: string) => {
          return name.length > MAX_NAME_LENGTH
            ? name.substring(0, MAX_NAME_LENGTH) + "..."
            : name;
        };

        const visibleJobs = isExpanded ? jobs : jobs.slice(0, MAX_CHIPS);
        const hiddenJobs = jobs.slice(MAX_CHIPS);
        const hiddenJobsCount = hiddenJobs.length;

        const toggleExpanded = () => {
          const newExpanded = new Set(expandedRows);

          if (isExpanded) {
            newExpanded.delete(buildingId);
          } else {
            newExpanded.add(buildingId);
          }
          setExpandedRows(newExpanded);
        };

        return (
          <div className="flex flex-wrap gap-1 items-center w-72 min-h-[24px]">
            {visibleJobs.map((job) => {
              const jobName = job.name || `Job ${job.id?.slice(0, 8)}`;
              const truncatedName = truncateName(jobName);

              return (
                <CustomTooltip key={job.id} content={jobName}>
                  <span className="bg-gray-200 text-gray-800 text-xs font-medium px-2 py-0.5 rounded-full">
                    {truncatedName}
                  </span>
                </CustomTooltip>
              );
            })}
            {!isExpanded && hiddenJobsCount > 0 && (
              <CustomTooltip
                content={hiddenJobs
                  .map((p) => p.name || `Job ${p.id?.slice(0, 8)}`)
                  .join(", ")}
              >
                <button
                  className="text-blue-600 text-xs whitespace-nowrap cursor-pointer hover:text-blue-800 bg-transparent border-none p-0"
                  type="button"
                  onClick={toggleExpanded}
                >
                  + {hiddenJobsCount} more
                </button>
              </CustomTooltip>
            )}
            {isExpanded && jobs.length > MAX_CHIPS && (
              <button
                className="text-blue-600 text-xs whitespace-nowrap cursor-pointer hover:text-blue-800 bg-transparent border-none p-0"
                type="button"
                onClick={toggleExpanded}
              >
                show less
              </button>
            )}
          </div>
        );
      },
    },
    {
      key: "registrationDate",
      label: tCommon("created"),
      sortable: true,
      renderCell: (item: any) => (
        <span className="text-gray-900 text-sm">
          {new Date(item.registrationDate + " UTC").toLocaleString()}
        </span>
      ),
    },
    {
      key: "actions",
      label: tCommon("actions"),
      renderCell: (item: any) => (
        <div className="flex space-x-2">
          <EditButton onClick={() => handleEditClick(item.originalBuilding)} />
          <DeleteButton
            onClick={() => handleDeleteClick(item.originalBuilding)}
          />
        </div>
      ),
    },
  ];

  const debouncedFetchBuildings = useMemo(
    () => debounce(() => fetchBuildings(), 300),
    [fetchBuildings],
  );

  useEffect(() => {
    return () => {
      debouncedFetchBuildings.cancel();
    };
  }, [debouncedFetchBuildings]);

  const handleSearchChange = (value: string) => {
    setSearch(value);
    setPage(1);
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
  };

  const handleItemsPerPageChange = (value: string) => {
    setCountPerPage(parseInt(value, 10));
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
      if (newActiveColumn === "registrationDate") {
        columnKey = "created_at";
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
        registrationDate: "desc",
      });
      setActiveSortColumn("registrationDate");
      setSortBy("created_at:desc");
    }
  };

  return (
    <div className="p-6">
      <div className="h-full w-full">
        <div className="flex flex-col h-full">
          <div className="flex justify-between items-center mb-6">
            <div className="flex flex-col gap-y-2">
              <Heading
                icon={<BuildingIcon className="text-main-primary" />}
                title={t("buildingManagement")}
              />
              <Breadcrumb crumbs={buildingManagementCrumbs} />
            </div>
            {hasManagerRole && (
              <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("createBuilding")}
              </PrimaryButton>
            )}
          </div>

          {/* Show initial loading state when no buildings are loaded */}
          {loadingBuildings && !hasFetched && buildings.length === 0 ? (
            <div className="flex justify-center items-center py-20">
              <div className="flex flex-col items-center space-y-4">
                <LoadingIndicator size="lg" />
                <div className="text-gray-500 text-lg font-medium">
                  {tCommon("loading")}...
                </div>
              </div>
            </div>
          ) : (
            <TableWithControls
              columns={columns}
              countPerPage={countPerPage}
              items={tableItems}
              loading={loadingBuildings}
              page={page}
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
              onSortChange={handleSortChange}
            />
          )}

          <BuildingEditModal
            data={selectedBuilding || undefined}
            open={isModalOpen}
            onClose={handleModalClose}
            onSubmit={async (data) => {
              try {
                await handleModalSubmit(data);
              } catch (error) {
                console.error("Error submitting building data:", error);
              }
            }}
          />

          <BuildingDeleteModal
            building={buildingToDelete}
            open={isDeleteModalOpen}
            onClose={handleDeleteModalClose}
            onSuccess={handleDeleteSuccess}
          />
        </div>
      </div>
    </div>
  );
}

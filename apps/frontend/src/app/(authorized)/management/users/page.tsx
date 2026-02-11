"use client";

import React, { useContext, useState, useEffect, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";
import { useRouter } from "next/navigation";
import { SortDescriptor } from "@heroui/react";
import debounce from "lodash/debounce";

import UserContext from "./user-context";

import IdWithTooltip from "@/components/common/IdWithTooltip";
import {
  UserResponseType,
  UserCreateRequestType,
  UserUpdateRequestType,
} from "@/types/user-types";
import { useAuth } from "@/app/auth-context";
import UserEditModal from "@/components/modals/user-edit-modal";
import UserDeleteModal from "@/components/modals/user-delete-modal";
import {
  PrimaryButton,
  EditButton,
  DeleteButton,
} from "@/components/common/button";
import { Heading } from "@/components/common/heading";
import { TableWithControls } from "@/components/common/custom-heroui/custom-table-with-controls";
import { UserIcon } from "@/components/icons";
import { generationService } from "@/lib/services/generation-service";
import { userService } from "@/lib/services/user-service";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { PlusIcon } from "@/components/icons";
import LoadingIndicator from "@/components/common/loading-indicator";

export default function UserManagementPage() {
  const {
    users,
    loadingUsers,
    page,
    setPage,
    countPerPage,
    setCountPerPage,
    totalCount,
    setSearch,
    fetchUsers,
    hasFetched,
    setSortBy,
  } = useContext(UserContext);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedUser, setSelectedUser] = useState<UserResponseType | null>(
    null,
  );
  const [userToDelete, setUserToDelete] = useState<UserResponseType | null>(
    null,
  );

  // Enhanced sort state management like folders page
  const [sortState, setSortState] = useState<{
    [key: string]: "asc" | "desc" | null;
  }>({
    lastName: null,
    firstName: null,
    emailAddress: null,
    registrationDate: "desc", // Default sort
  });

  const [activeSortColumn, setActiveSortColumn] =
    useState<string>("registrationDate");
  const [expandedRows, setExpandedRows] = useState<Set<string>>(new Set());

  const { user } = useAuth();
  const { t } = useTranslation("users");
  const { t: tCommon } = useTranslation("common");
  const { t: tJobs } = useTranslation("jobs");
  const router = useRouter();

  const debouncedFetchUsers = useMemo(
    () => debounce(() => fetchUsers(), 300),
    [fetchUsers],
  );

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  const hasManagerRole =
    user?.role === "MANAGER" || user?.role === "ADMINISTRATOR";

  const userManagementCrumbs = [
    { title: t("userManagement"), path: "/management/users" },
  ];

  const handleCreateClick = () => {
    setSelectedUser(null);
    setIsModalOpen(true);
  };

  const handleEditClick = (userData: UserResponseType) => {
    setSelectedUser(userData);
    setIsModalOpen(true);
  };

  const handleDeleteClick = (userData: UserResponseType) => {
    setUserToDelete(userData);
    setIsDeleteModalOpen(true);
  };

  const handleDeleteConfirm = async () => {
    if (!userToDelete) return;

    try {
      await userService.deleteUser(userToDelete.id);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("userDeletedSuccessfully"),
        color: "success",
      });
      debouncedFetchUsers();
      setIsDeleteModalOpen(false);
      setUserToDelete(null);
    } catch (error: any) {
      let errorMessage = t("failedToDeleteUser");

      if (error.response) {
        if (error.response.status === 401) {
          errorMessage = tCommon("authenticationFailed");
        } else if (error.response.status === 403) {
          errorMessage = tCommon("permissionDenied");
        } else if (error.response.status === 404) {
          errorMessage = t("userNotFound");
        } else if (error.response.status === 409) {
          errorMessage = t("cannotDeleteUser");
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

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
    setUserToDelete(null);
  };

  const handleCreateSubmit = async (data: UserCreateRequestType) => {
    try {
      await userService.createUser(data);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("userCreatedSuccessfully"),
        color: "success",
      });
      debouncedFetchUsers();
    } catch (error: any) {
      let errorMessage = t("failedToCreateUser");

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
          errorMessage = t("userExists");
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

  const handleEditSubmit = async (data: UserUpdateRequestType) => {
    if (!selectedUser) return;

    try {
      await userService.updateUser(selectedUser.id, data);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("userUpdatedSuccessfully"),
        color: "success",
      });
      debouncedFetchUsers();
    } catch (error: any) {
      let errorMessage = t("failedToUpdateUser");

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
          errorMessage = t("userNotFound");
        } else if (error.response.status === 409) {
          errorMessage = t("userExists");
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
    setSelectedUser(null);
  };

  const handleModalSubmit = async (data: UserUpdateRequestType) => {
    if (selectedUser) {
      await handleEditSubmit(data);
    } else {
      const createData: UserCreateRequestType = {
        firstName: data.firstName || "",
        lastName: data.lastName || "",
        emailAddress: data.emailAddress || "",
        password: data.password || "",
        role: data.role || "EDITOR",
        jobIds: [],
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

  const getJobNamesForUser = (user: UserResponseType) => {
    // Use jobs field directly from expanded API response
    const userWithJobs = user as any; // Type assertion to access jobs field

    if (userWithJobs.jobs && Array.isArray(userWithJobs.jobs)) {
      return userWithJobs.jobs.map((job: any) => ({
        id: job.id,
        name: job.name,
        generations: job.generations || [],
      }));
    }

    // Fallback to jobIds if jobs field is not available
    if (user.jobIds && Array.isArray(user.jobIds)) {
      return user.jobIds.map((id: string) => ({
        id,
        name: `Job ${id.slice(0, 8)}`,
      }));
    }

    return [];
  };

  // Prepare data for TableWithControls
  const tableItems = users
    .filter((usr: UserResponseType) => usr && !usr.deletedAt)
    .map((usr: UserResponseType) => ({
      id: usr.id || "",
      lastName: usr.lastName || "",
      firstName: usr.firstName || "",
      relatedJobs: getJobNamesForUser(usr),
      emailAddress: usr.emailAddress || "",
      registrationDate: usr.createdAt ? formatDate(usr.createdAt) : "-",
      originalUser: usr,
    }));

  const columns = [
    {
      key: "id",
      label: "ID",
      sortable: false,
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    { key: "lastName", label: t("lastName"), sortable: true },
    { key: "firstName", label: t("firstName"), sortable: true },
    {
      key: "relatedJobs",
      label: tCommon("jobs"),
      sortable: false,
      renderCell: (item: any) => {
        const jobs = item.relatedJobs;
        const userId = item.id;
        const isExpanded = expandedRows.has(userId);

        if (!jobs || jobs.length === 0) return "-";

        const MAX_CHIPS = 2;
        const MAX_NAME_LENGTH = 10;

        const truncateName = (name: string) =>
          name.length > MAX_NAME_LENGTH
            ? name.substring(0, MAX_NAME_LENGTH) + "..."
            : name;

        const visibleJobs = isExpanded ? jobs : jobs.slice(0, MAX_CHIPS);
        const hiddenJobs = jobs.slice(MAX_CHIPS);
        const hiddenJobsCount = hiddenJobs.length;

        const toggleExpanded = () => {
          const newExpanded = new Set(expandedRows);

          if (isExpanded) newExpanded.delete(userId);
          else newExpanded.add(userId);
          setExpandedRows(newExpanded);
        };

        return (
          <div className="flex flex-wrap gap-1 items-center w-72 min-h-[24px]">
            {visibleJobs.map(
              (
                job: {
                  id: string;
                  name: string;
                  generations?: Array<{ id: string }>;
                },
                _index: number,
              ) => {
                const truncatedName = truncateName(job.name);

                const handleClick = async () => {
                  if (!job.id) {
                    addToast({
                      title: tJobs("jobNotReady", { ns: "jobs" }),
                      description: tJobs("noGenerationFound", { ns: "jobs" }),
                      color: "warning",
                    });

                    return;
                  }

                  try {
                    const generationResponse =
                      await generationService.getGenerations(1, 1, job.id);
                    const firstGeneration = generationResponse.items?.[0];

                    if (firstGeneration?.id) {
                      router.push(
                        `/jobs/${job.id}/generations/${firstGeneration.id}`,
                      );

                      return;
                    }
                  } catch (error) {
                    console.error(
                      "Failed to load generation for job chip:",
                      error,
                    );
                  }

                  addToast({
                    title: tJobs("jobNotReady", { ns: "jobs" }),
                    description: tJobs("noGenerationFound", { ns: "jobs" }),
                    color: "warning",
                  });
                };

                return (
                  <button
                    key={job.id}
                    className="text-blue-600 hover:text-blue-800 hover:underline text-xs bg-gray-100 px-2 py-0.5 rounded-full"
                    title={job.name}
                    type="button"
                    onClick={handleClick}
                  >
                    {truncatedName}
                  </button>
                );
              },
            )}

            {!isExpanded && hiddenJobsCount > 0 && (
              <button
                className="text-blue-600 text-xs whitespace-nowrap cursor-pointer hover:text-blue-800 bg-transparent border-none p-0"
                title={hiddenJobs
                  .map((p: { id: string; name: string }) => p.name)
                  .join(", ")}
                type="button"
                onClick={toggleExpanded}
              >
                + {hiddenJobsCount} more
              </button>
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
    { key: "emailAddress", label: tCommon("email"), sortable: true },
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
          <EditButton onClick={() => handleEditClick(item.originalUser)} />
          <DeleteButton onClick={() => handleDeleteClick(item.originalUser)} />
        </div>
      ),
    },
  ];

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
      } else if (newActiveColumn === "lastName") {
        columnKey = "last_name";
      } else if (newActiveColumn === "firstName") {
        columnKey = "first_name";
      } else if (newActiveColumn === "emailAddress") {
        columnKey = "email_address";
      }

      // Single column sorting: pass only the clicked column
      const newSortBy = `${columnKey}:${newDirection}`;

      setSortBy(newSortBy);
    } else {
      // Reset to default sort
      setSortState({
        lastName: null,
        firstName: null,
        emailAddress: null,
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
                icon={<UserIcon className="text-main-primary" />}
                title={t("userManagement")}
              />
              <Breadcrumb crumbs={userManagementCrumbs} />
            </div>
            {hasManagerRole && (
              <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("createUser")}
              </PrimaryButton>
            )}
          </div>

          {loadingUsers && !hasFetched && users.length === 0 ? (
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
              loading={loadingUsers}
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

          <UserEditModal
            data={selectedUser || undefined}
            open={isModalOpen}
            onClose={handleModalClose}
            onSubmit={async (data) => {
              try {
                await handleModalSubmit(data);
              } catch (error) {
                console.error("Error submitting user data:", error);
              }
            }}
          />

          <UserDeleteModal
            open={isDeleteModalOpen}
            user={userToDelete || undefined}
            onClose={handleDeleteModalClose}
            onConfirm={handleDeleteConfirm}
          />
        </div>
      </div>
    </div>
  );
}

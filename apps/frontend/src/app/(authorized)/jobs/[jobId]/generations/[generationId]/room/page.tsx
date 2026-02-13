"use client";

import React, { useEffect, useState, useContext } from "react";
import { useParams } from "next/navigation";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";

import { GenerationStatusGuard } from "../generation-status-guard";

import { RoomContext } from "./room-context";

import {
  RoomResponseType,
  RoomCreateRequestType,
  RoomUpdateRequestType,
} from "@/types/room-types";
import RoomEditModal from "@/components/modals/room-edit-modal";
import RoomDeleteModal from "@/components/modals/room-delete-modal";
import { Heading } from "@/components/common/heading";
import { TableWithControls } from "@/components/common/custom-heroui/custom-table-with-controls";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { FileIcon, PlusIcon } from "@/components/icons";
import { PrimaryButton } from "@/components/common/button";
import RoomRegisterModal from "@/components/modals/create/RoomRegisterModal";
import { jobService } from "@/lib/services/job-service";
import { roomService } from "@/lib/services/room-service";
import IdWithTooltip from "@/components/common/IdWithTooltip";
import LoadingIndicator from "@/components/common/loading-indicator";

export default function RoomListPage() {
  const { t } = useTranslation("rooms");
  const { t: tCommon } = useTranslation("common");
  // const { isEditor } = useAuth();
  const params = useParams();
  const rawJobId = params.jobId;
  const jobId = Array.isArray(rawJobId) ? rawJobId[0] : rawJobId;
  const generationId = params.generationId as string;

  // Use RoomContext for pagination, search, and data
  const {
    rooms,
    loadingRooms,
    page,
    setPage,
    countPerPage,
    setCountPerPage,
    totalCount,
    setSearch,
    setJobId,
    fetchRooms,
    hasFetched,
  } = useContext(RoomContext);

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedRoom, setSelectedRoom] = useState<RoomResponseType | null>(
    null,
  );
  const [roomToDelete, setRoomToDelete] = useState<RoomResponseType | null>(
    null,
  );
  const [job, setJob] = React.useState({
    id: "",
    name: "",
    builtYear: "",
    summary: "",
    status: "",
    description: "",
  });

  const roomManagementCrumbs = [
    { title: t("jobManagement", { ns: "navigation" }), path: "/" },
    { title: job.name, path: `/jobs/${jobId}/generations/${generationId}` },
    {
      title: t("roomMaster", { ns: "navigation" }),
      path: `/jobs/${jobId}/generations/${generationId}/room`,
    },
  ];

  const handleCreateClick = () => {
    setIsCreateModalOpen(true);
  };

  const handleCreateModalClose = () => {
    setIsCreateModalOpen(false);
  };

  const handleCreateSuccess = () => {
    fetchRooms(); // Refresh the room list
  };

  // const handleEditClick = (roomData: RoomResponseType) => {
  //   setSelectedRoom(roomData);
  //   setIsModalOpen(true);
  // };

  // const handleDeleteClick = (roomData: RoomResponseType) => {
  //   if (isEditor()) {
  //     addToast({
  //       timeout: 4000,
  //       title: tCommon("error"),
  //       description: t("editorCannotDeleteRoom"),
  //       color: "danger",
  //     });

  //     return;
  //   }
  //   setRoomToDelete(roomData);
  //   setIsDeleteModalOpen(true);
  // };

  const handleDeleteConfirm = async () => {
    if (!roomToDelete) return;

    try {
      await roomService.softDeleteRoom(roomToDelete.id);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("roomDeletedSuccessfully"),
        color: "success",
      });
      fetchRooms();
    } catch (error: any) {
      let errorMessage = t("failedToDeleteRoom");

      if (error.response) {
        if (error.response.status === 401) {
          errorMessage = tCommon("authenticationFailed");
        } else if (error.response.status === 403) {
          errorMessage = t("editorCannotDeleteRoom");
        } else if (error.response.status === 404) {
          errorMessage = t("roomNotFound");
        } else if (error.response.status === 409) {
          errorMessage = t("cannotDeleteRoom");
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
    setRoomToDelete(null);
  };

  const handleCreateSubmit = async (data: RoomCreateRequestType) => {
    try {
      await roomService.saveRoom({ ...data, jobId }, null);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("roomCreatedSuccessfully"),
        color: "success",
      });
      fetchRooms();
    } catch (error: any) {
      let errorMessage = t("failedToCreateRoom");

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
          errorMessage = t("roomExists");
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

  const handleEditSubmit = async (data: RoomUpdateRequestType) => {
    if (!selectedRoom) return;

    try {
      await roomService.saveRoom({ ...data, jobId }, selectedRoom.id);
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("roomUpdatedSuccessfully"),
        color: "success",
      });
      fetchRooms();
    } catch (error: any) {
      let errorMessage = t("failedToUpdateRoom");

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
          errorMessage = t("roomNotFound");
        } else if (error.response.status === 409) {
          errorMessage = t("roomExists");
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
    setSelectedRoom(null);
  };

  const handleModalSubmit = async (
    data: RoomCreateRequestType | RoomUpdateRequestType,
  ) => {
    try {
      if (selectedRoom) {
        await handleEditSubmit(data as RoomUpdateRequestType);
      } else {
        await handleCreateSubmit(data as RoomCreateRequestType);
      }
      handleModalClose();
    } catch (error) {
      console.error("Error submitting room data:", error);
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
    const date = new Date(dateString);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    const hours = String(date.getHours()).padStart(2, "0");
    const minutes = String(date.getMinutes()).padStart(2, "0");
    const seconds = String(date.getSeconds()).padStart(2, "0");

    return `${year}/${month}/${day} ${hours}:${minutes}:${seconds}`;
  };

  const tableItems = rooms
    .filter((room: RoomResponseType) => room && !room.deletedAt)
    .map((room: RoomResponseType) => ({
      id: room.id || "",
      name: room.name || "",
      createdAt: room.createdAt ? formatDate(room.createdAt) : "-",
      originalRoom: room,
    }));

  const columns = [
    {
      key: "id",
      label: "ID",
      sortable: false,
      width: "50%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "name",
      label: t("roomName"),
      sortable: false,
      width: "50%",
      href: `/jobs/${jobId}/generations/${generationId}/room/[id]`,
      renderCell: (item: any) => {
        const isDummy = item.name?.toLowerCase().includes("empty");

        return (
          <span
            className={`underline ${isDummy ? "text-gray-500 italic" : ""}`}
          >
            {item.name}
          </span>
        );
      },
    },
    // TODO: Created date column removed - uncomment below if needed in the future
    // {
    //   key: "createdAt",
    //   label: tCommon("created"),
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
    //   renderCell: (item: any) => (
    //     <div className="flex space-x-2">
    //       <EditButton onClick={() => handleEditClick(item.originalRoom)} />
    //       {!isEditor() && (
    //         <DeleteButton
    //           onClick={() => handleDeleteClick(item.originalRoom)}
    //         />
    //       )}
    //     </div>
    //   ),
    // },
  ];

  // Set jobId in context when it changes
  useEffect(() => {
    if (typeof jobId === "string" && jobId) {
      setJobId(jobId);
    }
  }, [jobId, setJobId]);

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

  if (!jobId) {
    return <div>Error: Job ID is required.</div>;
  }

  return (
    <GenerationStatusGuard>
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading
                  icon={<FileIcon className="text-main-primary" />}
                  title={t("jobManagement", { ns: "navigation" })}
                />
                <Breadcrumb crumbs={roomManagementCrumbs} />
              </div>
              <PrimaryButton icon={<PlusIcon />} onClick={handleCreateClick}>
                {t("newRoom")}
              </PrimaryButton>
            </div>

            {loadingRooms && !hasFetched && rooms.length === 0 ? (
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
                loading={loadingRooms}
                page={page}
                totalCount={totalCount}
                onItemsPerPageChange={handleItemsPerPageChange}
                onPageChange={handlePageChange}
                onSearchChange={handleSearchChange}
              />
            )}
          </div>
        </div>

        <RoomRegisterModal
          generationId={params.generationId as string}
          isOpen={isCreateModalOpen}
          jobId={jobId}
          onClose={handleCreateModalClose}
          onSuccess={handleCreateSuccess}
        />

        <RoomEditModal
          data={(selectedRoom as RoomCreateRequestType) || undefined}
          open={isModalOpen}
          onClose={handleModalClose}
          onSubmit={handleModalSubmit}
        />

        <RoomDeleteModal
          open={isDeleteModalOpen}
          room={roomToDelete || undefined}
          onClose={handleDeleteModalClose}
          onConfirm={handleDeleteConfirm}
        />
      </div>
    </GenerationStatusGuard>
  );
}

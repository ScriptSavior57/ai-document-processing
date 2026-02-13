"use client";

import React, { useEffect, useState, useRef, Suspense } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { useTranslation } from "react-i18next";
import { Tab, Tabs, addToast } from "@heroui/react";

import { GenerationStatusGuard } from "../../generation-status-guard";

import { drawingService } from "@/lib/services/drawing-service";
import { jobService } from "@/lib/services/job-service";
import { downloadService } from "@/lib/services/download-service";
import { drawingFigureApi } from "@/lib/services/drawing-figure-service";
import { equipmentRelationService } from "@/lib/services/equipment-relation-service";
import { drawingRoomApi } from "@/lib/services/drawing-room-service";
import { drawingRelationService } from "@/lib/services/drawing-relation-service";
import FloorsByDrawingTable from "@/components/tables/floors-by-drawing-table";
import RoomsByDrawingTable from "@/components/tables/rooms-by-drawing-table";
import FiguresByDrawingTable from "@/components/tables/table-figures-by-drawing-table";
import EquipmentsByDrawingTable from "@/components/tables/equipments-by-drawing-table";
import {
  DrawingWithContextResponseType,
  getExtractedDrawingTypeLabel,
} from "@/types/drawing-types";
import { JobResponseType } from "@/types/job-types";
import {
  DrawingEquipmentExpandResponseType,
  DrawingFigureExpandResponseType,
  DrawingRoomExpandResponseType,
} from "@/types/relation-types";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { Heading } from "@/components/common/heading";
import {
  PrimaryButton,
  EditButton,
  DeleteButton,
} from "@/components/common/button";
import { ChevronLeft, ChevronRight, FileIcon } from "@/components/icons";
import LoadingIndicator from "@/components/common/loading-indicator";
import { Canvas } from "@/components/common/canvas";
import DrawingEditModal from "@/components/modals/edit/DrawingEditModal";
import DrawingDeleteModal from "@/components/modals/delete/DrawingDeleteModal";
import DrawingRoomRegisterModal from "@/components/modals/create/DrawingRoomRegisterModal";

function DrawingDetailPageContent() {
  const { t } = useTranslation("diagrams");
  const { t: tCommon } = useTranslation("common");
  const { t: tJob } = useTranslation("jobs");

  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const previewRef = useRef<HTMLDivElement>(null);

  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const drawingId = Array.isArray(params.drawingId)
    ? params.drawingId[0]
    : params.drawingId;
  const tabQuery = searchParams.get("tab");
  const highlightRelationIds =
    searchParams.get("highlightIds")?.split(",") ?? [];

  const [drawingData, setDrawingData] =
    useState<DrawingWithContextResponseType>({
      id: "",
      name: "",
      createdAt: "",
      updatedAt: "",
      deletedAt: "",
      file: "",
      page: 0,
      uploadedDrawingType: "",
      extractedType: "",
      uploadedFileId: "",
      previousDrawing: null,
      nextDrawing: null,
    });
  const [jobData, setJobData] = useState<JobResponseType | null>(null);
  const [loading, setLoading] = useState(true);
  const [imageLoading, setImageLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState(() => {
    // Available tabs in order: rooms, floors, figures, equipments
    const validTabs = ["rooms", "floors", "figures", "equipments"];

    return tabQuery && validTabs.includes(tabQuery) ? tabQuery : "rooms"; // Default to first tab
  });

  // Modal states
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [isDrawingRoomRegisterModalOpen, setIsDrawingRoomRegisterModalOpen] =
    useState(false);
  const [roomsRefreshTrigger, setRoomsRefreshTrigger] = useState(0);
  const [tableFigureNameFilter, setTableFigureNameFilter] = useState("");
  const [equipmentNameFilter, setEquipmentNameFilter] = useState("");
  const [roomNameFilter, setRoomNameFilter] = useState("");

  // Preview-specific state (commented out until we add detected elements functionality)
  // const [figureData, setFigureData] = useState<FigureItem[]>([]);
  // const [roomData, setRoomData] = useState<RoomItem[]>([]);
  const [equipmentData, setEquipmentData] = useState<
    DrawingEquipmentExpandResponseType[]
  >([]);
  const [imageSrc, setImageSrc] = useState("");
  const [backgroundImageSize, setBackgroundImageSize] = useState({
    width: 1,
    height: 1,
  });
  // Prev/Next computed from the current drawings list (Option 1)
  const [prevDrawingId, setPrevDrawingId] = useState<string | null>(null);
  const [nextDrawingId, setNextDrawingId] = useState<string | null>(null);

  // Canvas zoom state
  const [canvasZoom, setCanvasZoom] = useState<"fit" | number>("fit");

  // Table figure polygons state
  const [tableFigurePolygons, setTableFigurePolygons] = useState<
    DrawingFigureExpandResponseType[]
  >([]);

  // Room polygons state
  const [roomPolygons, setRoomPolygons] = useState<
    DrawingRoomExpandResponseType[]
  >([]);

  // Legend visibility state
  const [showTableFigures, setShowTableFigures] = useState(true);
  const [showEquipments, setShowEquipments] = useState(true);
  const [showRooms, setShowRooms] = useState(true);

  const handleImageLoad = (
    _event: React.SyntheticEvent<HTMLImageElement>,
  ) => {};

  // Dynamic breadcrumb configuration
  const getBreadcrumbs = () => {
    const jobName = jobData?.name || `Job ${jobId}`;

    return [
      { title: tJob("jobManagement"), path: "/" },
      { title: jobName, path: `/jobs/${jobId}/generations/${generationId}` },
      {
        title: t("drawingMaster"),
        path: `/jobs/${jobId}/generations/${generationId}/drawing`,
      },
      {
        title: `${t("drawingMaster")}${tCommon("details")}`,
        path: `/jobs/${jobId}/generations/${generationId}/drawing/${drawingId}`,
      },
    ];
  };

  const handlePrevious = () => {
    const targetId = prevDrawingId ?? drawingData.previousDrawing?.id;

    if (targetId) {
      const newSearchParams = new URLSearchParams(searchParams as any);

      if (highlightRelationIds.length > 0) {
        newSearchParams.set("highlightIds", highlightRelationIds.join(","));
      } else {
        newSearchParams.delete("highlightIds");
      }

      const query = newSearchParams.toString();

      router.push(
        `/jobs/${jobId}/generations/${generationId}/drawing/${targetId}${
          query ? `?${query}` : ""
        }`,
      );
    }
  };

  const handleNext = () => {
    const targetId = nextDrawingId ?? drawingData.nextDrawing?.id;

    if (targetId) {
      const newSearchParams = new URLSearchParams(searchParams as any);

      if (highlightRelationIds.length > 0) {
        newSearchParams.set("highlightIds", highlightRelationIds.join(","));
      } else {
        newSearchParams.delete("highlightIds");
      }

      const query = newSearchParams.toString();

      router.push(
        `/jobs/${jobId}/generations/${generationId}/drawing/${targetId}${
          query ? `?${query}` : ""
        }`,
      );
    }
  };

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

  // Modal handlers
  const handleEditClick = () => {
    setIsEditModalOpen(true);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
  };

  const handleEditSuccess = () => {
    // Refresh drawing data after successful edit
    const fetchUpdatedDrawing = async () => {
      if (!drawingId) return;

      try {
        const updatedDrawing = await drawingService.getDrawing(drawingId);

        setDrawingData((prev: DrawingWithContextResponseType) => ({
          ...prev,
          ...updatedDrawing,
        }));
      } catch (error) {
        console.error("Error refreshing drawing data:", error);
      }
    };

    fetchUpdatedDrawing();
  };

  const handleDeleteClick = () => {
    setIsDeleteModalOpen(true);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
  };

  const handleDeleteSuccess = () => {
    // Navigate back to drawing list after successful deletion
    router.push(`/jobs/${jobId}/generations/${generationId}/drawing`);
  };

  const handleDrawingRoomRegisterClick = () => {
    setIsDrawingRoomRegisterModalOpen(true);
  };

  const handleDrawingRoomRegisterModalClose = () => {
    setIsDrawingRoomRegisterModalOpen(false);
  };

  const handleDrawingRoomRegisterSuccess = () => {
    // Refresh the rooms table data
    setRoomsRefreshTrigger((prev) => prev + 1);
    setIsDrawingRoomRegisterModalOpen(false);

    addToast({
      timeout: 3000,
      title: tCommon("success"),
      description: "Drawing-room relation created successfully",
      color: "success",
    });
  };

  // Polygon click handlers - navigate to detail pages
  const handleTableFigureClick = (figure: DrawingFigureExpandResponseType) => {
    if (figure.tableFigureId) {
      router.push(
        `/jobs/${jobId}/generations/${generationId}/table-figure/${figure.tableFigureId}`,
      );
    }
  };

  const handleEquipmentClick = (
    equipment: DrawingEquipmentExpandResponseType,
  ) => {
    if (equipment.equipmentId) {
      router.push(
        `/jobs/${jobId}/generations/${generationId}/equipments/${equipment.equipmentId}`,
      );
    }
  };

  const handleRoomClick = (room: DrawingRoomExpandResponseType) => {
    if (room.roomId) {
      router.push(
        `/jobs/${jobId}/generations/${generationId}/room/${room.roomId}`,
      );
    }
  };

  // Polygon edit handler
  const handleEditPolygon = async (
    relationId: string,
    type: "table-figure" | "equipment" | "room",
    newPoints: number[],
  ) => {
    try {
      if (type === "room") {
        await drawingRelationService.updateRoomPolygon(relationId, newPoints);
      } else if (type === "table-figure") {
        await drawingRelationService.updateFigurePolygon(relationId, newPoints);
      } else if (type === "equipment") {
        // For equipment, find the relation to get drawingId and equipmentId
        const equipment = equipmentData.find((e) => e.id === relationId);

        if (equipment && drawingId && equipment.equipmentId) {
          await drawingRelationService.updateEquipmentPolygon(
            relationId,
            newPoints,
            drawingId,
            equipment.equipmentId,
          );
        } else {
          throw new Error("Equipment data not found");
        }
      }

      addToast({
        timeout: 3000,
        color: "success",
        title: t("common:success"),
        description: `${t("common:updated")} ${type}`,
      });

      // Refresh the specific data type to show the updated polygon
      if (!drawingId) return;

      try {
        if (type === "table-figure") {
          const tableFigureRelations = await drawingFigureApi.getDrawingFigure({
            drawingId: drawingId,
            expand: true,
            fetchAll: true,
          });

          setTableFigurePolygons(tableFigureRelations.items);
        } else if (type === "equipment") {
          const equipmentResponse =
            await equipmentRelationService.getDrawingEquipments({
              drawingId: drawingId,
              fetchAll: true,
            });

          if (equipmentResponse.items) {
            setEquipmentData(equipmentResponse.items);
          }
        } else if (type === "room") {
          const roomRelations = await drawingRoomApi.getDrawingRoom({
            drawingId: drawingId,
            expand: true,
            fetchAll: true,
          });

          if (roomRelations.items) {
            setRoomPolygons(roomRelations.items);
          }
        }
      } catch (refreshError) {
        console.error(
          "Failed to refresh data after polygon update:",
          refreshError,
        );
      }

      // Refresh the table data as well
      // setRoomsRefreshTrigger((prev) => prev + 1);
    } catch (error) {
      console.error(`Failed to update ${type} polygon:`, error);
      addToast({
        timeout: 3000,
        color: "danger",
        title: t("common:error"),
        description: `${t("common:failedToUpdate")} ${type}`,
      });
    }
  };

  // Polygon delete handler
  const handleDeletePolygon = async (
    relationId: string,
    type: "figure" | "equipment" | "room",
  ) => {
    try {
      if (type === "room") {
        await drawingRelationService.deleteDrawingRoom(relationId);
      } else if (type === "figure") {
        await drawingRelationService.deleteDrawingFigure(relationId);
      } else if (type === "equipment") {
        await drawingRelationService.deleteDrawingEquipment(relationId);
      }

      addToast({
        timeout: 3000,
        color: "success",
        title: t("common:success"),
        description: `${t("common:deleted")} ${type}`,
      });

      // Refresh the data
      // setRoomsRefreshTrigger((prev) => prev + 1);
    } catch (error) {
      console.error(`Failed to delete ${type} polygon:`, error);
      addToast({
        timeout: 3000,
        color: "danger",
        title: t("common:error"),
        description: `${t("common:failedToDelete")} ${type}`,
      });
    }
  };

  // Fetch drawing and job data
  useEffect(() => {
    const fetchData = async () => {
      if (!drawingId || !jobId) return;

      setLoading(true);
      setImageLoading(true);
      // Reset image source on data fetch
      setImageSrc("");

      try {
        // Fetch drawing, job, equipment, table-figure, and room data
        const [
          drawing,
          job,
          equipmentResponse,
          tableFigureRelations,
          roomRelations,
        ] = await Promise.all([
          drawingService.getDrawing(drawingId),
          jobService.getJob(jobId).catch(() => null),
          equipmentRelationService.getDrawingEquipments({
            drawingId: drawingId,
            fetchAll: true,
          }),
          drawingFigureApi
            .getDrawingFigure({
              drawingId: drawingId,
              expand: true,
              fetchAll: true,
            })
            .catch(() => ({
              items: [],
              meta: {
                page: 1,
                countPerPage: 10,
                totalPages: 0,
                totalCount: 0,
              },
            })),
          drawingRoomApi
            .getDrawingRoom({
              drawingId: drawingId,
              expand: true,
              fetchAll: true,
            })
            .catch(() => ({
              items: [],
              meta: {
                page: 1,
                countPerPage: 10,
                totalPages: 0,
                totalCount: 0,
              },
            })),
        ]);

        // Set drawing and job data
        setDrawingData(drawing);
        setJobData(job);

        // Set equipment data with pointsPt
        if (equipmentResponse.items) {
          setEquipmentData(equipmentResponse.items);
        }

        setTableFigurePolygons(tableFigureRelations.items);

        // Set room polygons
        if (roomRelations.items) {
          setRoomPolygons(roomRelations.items);
        }

        const bgSize = equipmentResponse.items[0]?.backgroundImageSize ||
          roomRelations.items[0]?.backgroundImageSize ||
          tableFigureRelations.items[0]?.backgroundImageSize || {
            width: 1600,
            height: 900,
          };

        setBackgroundImageSize({
          width: bgSize.width,
          height: bgSize.height,
        });
        // Option 1 prev/next: fetch the full drawings list for this job and compute prev/next
        try {
          if (jobId) {
            const allDrawings: (typeof drawingData)[] = [];
            const perPage = 50;
            // Fetch first page to get totalPages
            const firstPage = await drawingService.getDrawings({
              jobId: jobId,
              page: 1,
              countPerPage: perPage,
            });

            if (firstPage?.items) {
              allDrawings.push(...firstPage.items);
            }

            const totalPages = firstPage?.meta?.totalPages || 1;

            for (let p = 2; p <= totalPages; p++) {
              try {
                const resp = await drawingService.getDrawings({
                  jobId: jobId,
                  page: p,
                  countPerPage: perPage,
                });

                if (resp?.items) {
                  allDrawings.push(...resp.items);
                }
              } catch (e) {
                // Stop on error but keep what we have
                console.warn("Failed to fetch drawings page", p, e);
                break;
              }
            }

            // Find index of current drawing
            const idx = allDrawings.findIndex((d) => d.id === drawing?.id);

            if (idx !== -1) {
              setPrevDrawingId(allDrawings[idx - 1]?.id ?? null);
              setNextDrawingId(allDrawings[idx + 1]?.id ?? null);
            }
          }
        } catch (e) {
          console.warn("Failed to compute prev/next drawings:", e);
        }
      } catch (err: any) {
        setError(err.message || "Failed to load page data");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [drawingId, jobId, roomsRefreshTrigger]);

  useEffect(() => {
    const fetchImage = async () => {
      if (loading || !jobId || !drawingId) return;
      setImageLoading(true);
      try {
        // Use downloadService for authenticated API call
        const thumbnailPath = `${jobId}/extracted/drawings/thumbnails/${drawingId}.png`;
        const blob = await downloadService.getThumbnailBlob(thumbnailPath);

        // Convert blob to URL and set as image source
        const blobUrl = URL.createObjectURL(blob);

        setImageSrc(blobUrl);
      } catch {
        setImageSrc("");
      } finally {
        setImageLoading(false);
      }
    };

    fetchImage();

    return () => {
      if (imageSrc && imageSrc.startsWith("blob:")) {
        URL.revokeObjectURL(imageSrc);
      }
    };
  }, [loading, drawingId, jobId]);

  useEffect(() => {
    if (highlightRelationIds.length > 0) {
      previewRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [highlightRelationIds]);

  // Loading state
  if (loading) {
    return (
      <div className="p-6">
        <div className="flex justify-center items-center py-20">
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500">{tCommon("loading")}...</div>
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (error || !drawingData) {
    return (
      <div className="p-6">
        <div className="flex flex-col items-center justify-center py-20 space-y-4">
          <div className="text-danger text-center">
            <h2 className="text-xl font-semibold">{t("drawingNotFound")}</h2>
            <p className="text-sm mt-2">{t("drawingNotFoundOrRemoved")}</p>
          </div>
          <PrimaryButton
            onClick={() =>
              router.push(`/jobs/${jobId}/generations/${generationId}/drawing`)
            }
          >
            {t("returnToList")}
          </PrimaryButton>
        </div>
      </div>
    );
  }

  return (
    <GenerationStatusGuard>
      <div className="p-8">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading
                  icon={<FileIcon className="text-main-primary" />}
                  title={tJob("jobManagement")}
                />
                <Breadcrumb crumbs={getBreadcrumbs()} />
              </div>
            </div>

            {/* Drawing Details & Preview */}
            <div className="grid grid-cols-1 gap-8 mb-8">
              {/* Drawing Details Card */}
              <div className="bg-white p-6 rounded-lg">
                <div className="flex justify-between items-start mb-4">
                  <h3 className="text-lg font-semibold text-text-black">
                    {t("details")}
                  </h3>
                  <div className="flex gap-2">
                    <EditButton onClick={handleEditClick} />
                    <DeleteButton onClick={handleDeleteClick} />
                  </div>
                </div>
                <div className="space-y-4">
                  <div className="flex items-center">
                    <p className="w-48 text-body-m text-text-grey">
                      {tCommon("id")}
                    </p>
                    <p className="text-body-m-bold text-text-black font-mono break-all">
                      {drawingData.id}
                    </p>
                  </div>

                  <div className="flex items-center">
                    <p className="w-48 text-body-m text-text-grey">
                      {t("sourceFileName")}
                    </p>
                    <p className="text-body-m-bold text-text-black">
                      {drawingData.file || "—"}
                    </p>
                  </div>

                  <div className="flex items-center">
                    <p className="w-48 text-body-m text-text-grey">
                      {t("page")}
                    </p>
                    <p className="text-body-m-bold text-text-black">
                      {drawingData.page || "—"}
                    </p>
                  </div>

                  <div className="flex items-center">
                    <p className="w-48 text-body-m text-text-grey">
                      {tCommon("drawingName")}
                    </p>
                    <p className="text-body-m-bold text-text-black">
                      {drawingData.name || "—"}
                    </p>
                  </div>

                  <div className="flex items-center">
                    <p className="w-48 text-body-m text-text-grey">
                      {t("drawingType")}
                    </p>
                    <span className="inline-flex items-center px-2.5 py-1 rounded-full text-sm font-medium bg-primary-100 text-primary-800">
                      {drawingData.uploadedDrawingType
                        ? t(`types.${drawingData.uploadedDrawingType}`)
                        : "—"}
                    </span>
                  </div>

                  <div className="flex items-center">
                    <p className="w-48 text-body-m text-text-grey">
                      {t("extractedType")}
                    </p>
                    {(() => {
                      const { text, isDummy } = getExtractedTypeLabel(
                        drawingData.extractedType,
                      );

                      return (
                        <span
                          className={`inline-flex items-center px-2.5 py-1 rounded-full text-sm font-medium ${
                            isDummy
                              ? "bg-gray-100 text-gray-800"
                              : "bg-primary-100 text-primary-800"
                          }`}
                        >
                          {text}
                        </span>
                      );
                    })()}
                  </div>
                </div>
              </div>

              {/* Drawing Preview Card */}
              <div ref={previewRef} className="relative">
                {prevDrawingId && (
                  <button
                    aria-label="Previous drawing"
                    className="absolute left-2 top-1/2 -translate-y-1/2 bg-white rounded-full p-2 shadow-md hover:bg-gray-100 transition-colors z-10"
                    onClick={handlePrevious}
                  >
                    <ChevronLeft className="h-6 w-6" />
                  </button>
                )}
                {nextDrawingId && (
                  <button
                    aria-label="Next drawing"
                    className="absolute right-2 top-1/2 -translate-y-1/2 bg-white rounded-full p-2 shadow-md hover:bg-gray-100 transition-colors z-10"
                    onClick={handleNext}
                  >
                    <ChevronRight className="h-6 w-6" />
                  </button>
                )}
                <Canvas
                  altText="Drawing preview"
                  backgroundImage={imageSrc}
                  backgroundImageSize={backgroundImageSize}
                  equipmentShapes={equipmentData.filter(
                    (equipment) =>
                      !equipmentNameFilter ||
                      equipment.equipment?.name
                        ?.toLowerCase()
                        .includes(equipmentNameFilter.toLowerCase()),
                  )}
                  highlightIds={highlightRelationIds}
                  isLoading={imageLoading}
                  roomShapes={roomPolygons.filter(
                    (room) =>
                      !roomNameFilter ||
                      room.room?.name
                        ?.toLowerCase()
                        .includes(roomNameFilter.toLowerCase()),
                  )}
                  showEquipments={showEquipments}
                  showRooms={showRooms}
                  showTableFigures={showTableFigures}
                  tableFigureShapes={tableFigurePolygons.filter(
                    (figure) =>
                      !tableFigureNameFilter ||
                      figure.tableFigure?.name
                        ?.toLowerCase()
                        .includes(tableFigureNameFilter.toLowerCase()),
                  )}
                  zoom={canvasZoom}
                  onDeletePolygon={handleDeletePolygon}
                  onEditPolygon={handleEditPolygon}
                  onEquipmentClick={handleEquipmentClick}
                  onImageLoad={handleImageLoad}
                  onRoomClick={handleRoomClick}
                  onShowEquipmentsChange={setShowEquipments}
                  onShowRoomsChange={setShowRooms}
                  onShowTableFiguresChange={setShowTableFigures}
                  onTableFigureClick={handleTableFigureClick}
                  onZoomChange={setCanvasZoom}
                />
              </div>
            </div>

            {/* Related Data Table */}
            <div className="bg-background-white rounded-lg shadow-sm">
              <div className="p-4 md:p-6">
                <Tabs
                  aria-label="Related Data"
                  selectedKey={activeTab}
                  onSelectionChange={(key) => {
                    setActiveTab(key as string);
                    // Update URL with tab query while preserving highlight query
                    const newSearchParams = new URLSearchParams(searchParams);

                    newSearchParams.set("tab", key as string);
                    router.replace(
                      `${window.location.pathname}?${newSearchParams.toString()}`,
                      { scroll: false },
                    );
                  }}
                >
                  <Tab key="rooms" title={t("drawingRoom")}>
                    <div className="flex justify-between items-center mb-4 gap-4">
                      <input
                        className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 flex-1 max-w-xs"
                        placeholder={tCommon("filterByRoomName")}
                        type="text"
                        value={roomNameFilter}
                        onChange={(e) => setRoomNameFilter(e.target.value)}
                      />
                      <PrimaryButton onClick={handleDrawingRoomRegisterClick}>
                        {t("addDrawingRoomRelation")}
                      </PrimaryButton>
                    </div>
                    <div className="max-h-[400px] overflow-y-auto">
                      <RoomsByDrawingTable
                        drawingId={drawingId as string}
                        generationId={generationId}
                        refreshTrigger={roomsRefreshTrigger}
                        roomNameFilter={roomNameFilter}
                      />
                    </div>
                  </Tab>
                  <Tab key="floors" title={t("drawingFloor")}>
                    <div className="max-h-[400px] overflow-y-auto">
                      <FloorsByDrawingTable
                        drawingId={drawingId as string}
                        generationId={generationId}
                      />
                    </div>
                  </Tab>
                  <Tab key="figures" title={t("drawingFigure")}>
                    <div className="flex justify-between items-center mb-4 gap-4">
                      <input
                        className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 flex-1 max-w-xs"
                        placeholder={tCommon("filterByTableFigureName")}
                        type="text"
                        value={tableFigureNameFilter}
                        onChange={(e) =>
                          setTableFigureNameFilter(e.target.value)
                        }
                      />
                    </div>
                    <div className="max-h-[400px] overflow-y-auto">
                      <FiguresByDrawingTable
                        drawingId={drawingId as string}
                        generationId={generationId}
                        jobId={jobId}
                        tableFigureNameFilter={tableFigureNameFilter}
                      />
                    </div>
                  </Tab>
                  <Tab key="equipments" title={t("drawingEquipment")}>
                    <div className="flex justify-between items-center mb-4 gap-4">
                      <input
                        className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 flex-1 max-w-xs"
                        placeholder={tCommon("filterByEquipmentName")}
                        type="text"
                        value={equipmentNameFilter}
                        onChange={(e) => setEquipmentNameFilter(e.target.value)}
                      />
                    </div>
                    <div className="max-h-[400px] overflow-y-auto">
                      <EquipmentsByDrawingTable
                        drawingId={drawingId as string}
                        equipmentNameFilter={equipmentNameFilter}
                        generationId={generationId}
                      />
                    </div>
                  </Tab>
                </Tabs>
              </div>
            </div>
          </div>
        </div>
      </div>
      <DrawingEditModal
        drawing={drawingData}
        isOpen={isEditModalOpen}
        onClose={handleEditModalClose}
        onSuccess={handleEditSuccess}
      />
      <DrawingDeleteModal
        drawing={drawingData}
        isOpen={isDeleteModalOpen}
        onClose={handleDeleteModalClose}
        onSuccess={handleDeleteSuccess}
      />
      <DrawingRoomRegisterModal
        backgroundImageSize={backgroundImageSize}
        drawingId={drawingId as string}
        isOpen={isDrawingRoomRegisterModalOpen}
        jobId={jobId}
        onClose={handleDrawingRoomRegisterModalClose}
        onSuccess={handleDrawingRoomRegisterSuccess}
      />
    </GenerationStatusGuard>
  );
}

export default function DrawingDetailPage() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <DrawingDetailPageContent />
    </Suspense>
  );
}

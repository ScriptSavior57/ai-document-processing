"use client";

import React, { useEffect, useState } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { GenerationStatusGuard } from "../../generation-status-guard";

import { tableFigureService } from "@/lib/services/table-figure-service";
import { jobService } from "@/lib/services/job-service";
import { downloadService } from "@/lib/services/download-service";
import { tableFigureRelationService } from "@/lib/services/table-figure-relation-service";
import {
  TableFigureExpandedResponseType,
  getExtractedTableTypeLabel,
} from "@/types/table-figure-types";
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
import { FileIcon } from "@/components/icons";
import LoadingIndicator from "@/components/common/loading-indicator";
import { Canvas } from "@/components/common/canvas";
import TableFigureEditModal from "@/components/modals/edit/TableFigureEditModal";
import TableFigureDeleteModal from "@/components/modals/delete/TableFigureDeleteModal";

// Define the table figure record structure
interface TableFigureCell {
  id: string;
  text: string;
}
interface TableFigureRecord {
  id: string;
  cells: TableFigureCell[];
}

export default function TableFigureDetailPage() {
  const { t } = useTranslation("figures");
  const { t: tCommon } = useTranslation("common");
  const { t: tJob } = useTranslation("jobs");

  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();

  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const tableFigureId = Array.isArray(params.figureId)
    ? params.figureId[0]
    : params.figureId;

  // Prev/Next handlers for table figure
  const handlePrevious = () => {
    const targetId = prevFigureId;

    if (targetId) {
      const newSearchParams = new URLSearchParams(searchParams as any);

      if (highlightRelationIds.length > 0) {
        newSearchParams.set("highlightIds", highlightRelationIds.join(","));
      } else {
        newSearchParams.delete("highlightIds");
      }

      const query = newSearchParams.toString();

      router.push(
        `/jobs/${jobId}/generations/${generationId}/table-figure/${targetId}${
          query ? `?${query}` : ""
        }`,
      );
    }
  };

  const handleNext = () => {
    const targetId = nextFigureId;

    if (targetId) {
      const newSearchParams = new URLSearchParams(searchParams as any);

      if (highlightRelationIds.length > 0) {
        newSearchParams.set("highlightIds", highlightRelationIds.join(","));
      } else {
        newSearchParams.delete("highlightIds");
      }

      const query = newSearchParams.toString();

      router.push(
        `/jobs/${jobId}/generations/${generationId}/table-figure/${targetId}${
          query ? `?${query}` : ""
        }`,
      );
    }
  };

  const highlightRelationIds =
    searchParams.get("highlightIds")?.split(",") ?? [];

  const [tableFigureData, setTableFigureData] =
    useState<TableFigureExpandedResponseType>({
      id: "",
      name: "",
      extractedType: "",
      uploadedDrawingType: "",
      createdAt: "",
      updatedAt: "",
      deletedAt: "",
      columns: null,
      columnWithCode: null,
      records: null,
      jobId: "",
    });
  const [jobData, setJobData] = useState<JobResponseType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [previewLoading, setPreviewLoading] = useState(true);
  const [imageSrc, setImageSrc] = useState("");
  const [backgroundImageSize, setBackgroundImageSize] = useState({
    width: 1,
    height: 1,
  });
  // Prev/Next computed from the current table-figure list (Option 1)
  const [prevFigureId, setPrevFigureId] = useState<string | null>(null);
  const [nextFigureId, setNextFigureId] = useState<string | null>(null);

  const [isTableFigureTableExpanded, setIsTableFigureTableExpanded] =
    useState(false);

  // Canvas zoom state
  const [canvasZoom, setCanvasZoom] = useState<"fit" | number>("fit");

  // Legend visibility state

  // Modal states for Edit functionality
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);

  // Related data states
  const [relatedDrawing, setRelatedDrawing] = useState<any>(null);
  const [relatedEquipments, setRelatedEquipments] = useState<any[]>([]);
  const [relatedDataLoading, setRelatedDataLoading] = useState(false);

  // Fetch table figure and job data
  useEffect(() => {
    const fetchData = async () => {
      if (!tableFigureId || !jobId) return;

      setLoading(true);
      setPreviewLoading(true);
      // Reset image source on data fetch
      setImageSrc("");

      try {
        // Fetch table figure, job, and diagram data in parallel
        const [tableFigure, job] = await Promise.all([
          tableFigureService.getTableFigure(tableFigureId),
          jobService.getJob(jobId).catch(() => null),
        ]);

        setTableFigureData(tableFigure);
        setJobData(job);

        // Fetch related drawing and equipments
        setRelatedDataLoading(true);
        try {
          const [drawingRes, equipmentRes] = await Promise.all([
            tableFigureRelationService.getFigureDrawings({
              figureId: tableFigureId,
              expand: true,
              fetchAll: true,
            }),
            tableFigureRelationService.getFigureEquipments({
              figureId: tableFigureId,
              expand: true,
              fetchAll: true,
            }),
          ]);

          setRelatedDrawing(drawingRes.items?.[0] || null);
          setRelatedEquipments(equipmentRes.items || []);
        } catch (err) {
          console.error("Failed to fetch related data:", err);
        } finally {
          setRelatedDataLoading(false);
        }

        // Option 1 prev/next: fetch the full table-figure list for this job and compute prev/next
        try {
          if (jobId) {
            const allFigures: { id: string }[] = [];
            const perPage = 50;

            // Fetch first page
            const first = await tableFigureService.getTableFigures(
              1,
              perPage,
              jobId,
            );

            if (first?.items) {
              allFigures.push(...first.items);
            }

            const totalPages = first?.meta?.totalPages || 1;

            for (let p = 2; p <= totalPages; p++) {
              try {
                const resp = await tableFigureService.getTableFigures(
                  p,
                  perPage,
                  jobId,
                );

                if (resp?.items) {
                  allFigures.push(...resp.items);
                }
              } catch (err) {
                console.warn("Failed to fetch table-figures page", p, err);
                break;
              }
            }

            const idx = allFigures.findIndex((f) => f.id === tableFigureId);

            if (idx !== -1) {
              setPrevFigureId(allFigures[idx - 1]?.id || null);
              setNextFigureId(allFigures[idx + 1]?.id || null);
            }
          }
        } catch (e) {
          console.warn("Failed to compute prev/next table figures:", e);
        }
      } catch (err: any) {
        console.error("Failed to fetch table figure details:", err);
        setError(err.message || "Failed to load table figure details");
        setImageSrc("");
        setPreviewLoading(false);
      } finally {
        setLoading(false);
      }
    };

    fetchData();

    return () => {
      if (imageSrc && imageSrc.startsWith("blob:")) {
        URL.revokeObjectURL(imageSrc);
      }
    };
  }, [tableFigureId, jobId]);

  useEffect(() => {
    const fetchImage = async () => {
      if (loading || !jobId || !tableFigureId) return;

      setPreviewLoading(true);
      try {
        // Use downloadService for authenticated API call
        const thumbnailPath = `${jobId}/extracted/figures/thumbnails/${tableFigureId}.png`;

        console.log("thumbnailPath", thumbnailPath);
        const blob = await downloadService.getThumbnailBlob(thumbnailPath);

        // Convert blob to URL and set as image source
        const blobUrl = URL.createObjectURL(blob);

        setImageSrc(blobUrl);

        const img = new Image();

        img.onload = () => {
          const width = img.width;
          const height = img.height;

          setBackgroundImageSize({
            width: width,
            height: height,
          });
        };

        img.src = blobUrl;
      } catch (err) {
        console.error("Failed to load table figure image:", err);
        setImageSrc("");
      } finally {
        setPreviewLoading(false);
      }
    };

    fetchImage();

    return () => {
      if (imageSrc && imageSrc.startsWith("blob:")) {
        URL.revokeObjectURL(imageSrc);
      }
    };
  }, [loading, tableFigureId, jobId]);

  const getTypeDisplay = (type: string | null | undefined): string => {
    return getExtractedTableTypeLabel(type, t);
  };

  const handleImageLoad = (event: React.SyntheticEvent<HTMLImageElement>) => {
    const img = event.target as HTMLImageElement;

    console.log("Image loaded - Natural size:", {
      width: img.naturalWidth,
      height: img.naturalHeight,
    });
    console.log("Background image size:", backgroundImageSize);
  };

  // Edit handlers
  const handleEditClick = () => {
    setIsEditModalOpen(true);
  };

  // Polygon click handlers - navigate to detail pages
  const handleTableFigureClick = (_figure: DrawingFigureExpandResponseType) => {
    // Already on table figure page, don't navigate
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

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
  };

  const handleEditSuccess = () => {
    // Refresh table figure data
    const fetchUpdatedTableFigure = async () => {
      if (!tableFigureId) return;

      try {
        const updatedTableFigure =
          await tableFigureService.getTableFigure(tableFigureId);

        setTableFigureData(updatedTableFigure);
      } catch (error) {
        console.error("Error refreshing table figure data:", error);
      }
    };

    fetchUpdatedTableFigure();
  };

  // Delete handlers
  const handleDeleteClick = () => {
    setIsDeleteModalOpen(true);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
  };

  const handleDeleteSuccess = () => {
    // Redirect to table figures list page after successful deletion
    window.location.href = `/jobs/${jobId}/generations/${generationId}/table-figure`;
  };

  // Dynamic breadcrumb configuration
  const getBreadcrumbs = () => {
    const jobName = jobData?.name || `Job ${jobId}`;

    return [
      { title: tJob("jobManagement"), path: "/" },
      { title: jobName, path: `/jobs/${jobId}/generations/${generationId}` },
      {
        title: t("tableFigureMaster"),
        path: `/jobs/${jobId}/generations/${generationId}/table-figure`,
      },
      {
        title: `${t("tableFigureMaster")}${tCommon("details")}`,
        path: `/jobs/${jobId}/generations/${generationId}/table-figure/${tableFigureId}`,
      },
    ];
  };

  // Render table figure table based on columns and records
  const renderTableFigureTable = () => {
    if (
      !tableFigureData.columns ||
      !tableFigureData.records ||
      tableFigureData.records.length === 0
    ) {
      return (
        <div className="text-center py-8 text-gray-500">
          {t("noTableDataAvailable")}
        </div>
      );
    }

    const columns = tableFigureData.columns as string[];

    if (columns.length === 0) {
      return (
        <div className="text-center py-8 text-gray-500">
          {t("noTableDataAvailable")}
        </div>
      );
    }

    return (
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="bg-gray-100">
              {columns.map((column, index) => (
                <th
                  key={index}
                  className="px-4 py-3 text-left text-sm font-semibold text-gray-700"
                >
                  {column}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {tableFigureData.records?.map(
              (record: unknown, rowIndex: number) => {
                const tableFigureRecord = record as TableFigureRecord;

                return (
                  <tr key={rowIndex} className="hover:bg-gray-50">
                    {tableFigureRecord.cells.map(
                      (cell: any, cellIndex: number) => {
                        const cellContent =
                          typeof cell === "string"
                            ? cell
                            : cell?.text !== undefined
                              ? cell.text
                              : "";

                        return (
                          <td
                            key={cellIndex}
                            className="px-4 py-3 text-sm text-gray-900"
                            title={cell?.id || ""}
                          >
                            {cellContent}
                          </td>
                        );
                      },
                    )}
                  </tr>
                );
              },
            )}
          </tbody>
        </table>
      </div>
    );
  };

  // Loading state
  if (loading) {
    return (
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex justify-center items-center py-20">
            <div className="flex flex-col items-center space-y-4">
              <LoadingIndicator size="lg" />
              <div className="text-gray-500">{tCommon("loading")}</div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (error || !tableFigureData) {
    return (
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col items-center justify-center py-20 space-y-4">
            <div className="text-danger text-center">
              <h2 className="text-xl font-semibold">
                {t("tableFigureNotFound")}
              </h2>
              <p className="text-sm mt-2">
                {t("tableFigureNotFoundOrRemoved")}
              </p>
            </div>
            <PrimaryButton
              onClick={() =>
                router.push(
                  `/jobs/${jobId}/generations/${generationId}/table-figure`,
                )
              }
            >
              {t("returnToList")}
            </PrimaryButton>
          </div>
        </div>
      </div>
    );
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
                  title={tJob("jobManagement")}
                />
                <Breadcrumb crumbs={getBreadcrumbs()} />
              </div>
              <div className="flex gap-2">
                {prevFigureId && (
                  <button
                    className="bg-white rounded-full p-2 shadow-md hover:bg-gray-100 transition-colors"
                    onClick={handlePrevious}
                  >
                    <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24">
                      <path
                        d="M15 6l-6 6 6 6"
                        stroke="currentColor"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                      />
                    </svg>
                  </button>
                )}
                {nextFigureId && (
                  <button
                    className="bg-white rounded-full p-2 shadow-md hover:bg-gray-100 transition-colors"
                    onClick={handleNext}
                  >
                    <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24">
                      <path
                        d="M9 6l6 6-6 6"
                        stroke="currentColor"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                      />
                    </svg>
                  </button>
                )}
              </div>
            </div>

            {/* 3:1 Layout */}
            <div className="grid grid-cols-4 gap-6 mb-8 flex-1 min-h-0">
              {/* Left Column (3/4) - Table Figure Details */}
              <div className="col-span-3 space-y-6 flex flex-col min-h-0">
                {/* Table Figure Details Card */}
                <div className="bg-white p-6 rounded-lg">
                  <div className="flex justify-between items-start mb-4">
                    <h3 className="text-lg font-semibold text-text-black">
                      {tCommon("details")}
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
                        {tableFigureData.id}
                      </p>
                    </div>
                    <div className="flex items-center">
                      <p className="w-48 text-body-m text-text-grey">
                        {tCommon("tableName")}
                      </p>
                      <p className="text-body-m-bold text-text-black">
                        {tableFigureData.name || "—"}
                      </p>
                    </div>
                    <div className="flex items-center">
                      <p className="w-48 text-body-m text-text-grey">
                        {tCommon("extractedTableType")}
                      </p>
                      <p className="text-body-m-bold text-text-black">
                        {getTypeDisplay(tableFigureData.extractedType)}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Table Figure Preview Card */}
                <div className="flex-1 min-h-0 overflow-hidden bg-white rounded-lg shadow-sm">
                  <Canvas
                    altText="Figure preview"
                    backgroundImage={imageSrc}
                    backgroundImageSize={backgroundImageSize}
                    className="w-full h-full"
                    equipmentShapes={[]}
                    highlightIds={highlightRelationIds}
                    isLoading={previewLoading}
                    roomShapes={[]}
                    showEquipments={undefined}
                    showRooms={undefined}
                    showTableFigures={undefined}
                    tableFigureShapes={[]}
                    zoom={canvasZoom}
                    onEquipmentClick={handleEquipmentClick}
                    onImageLoad={handleImageLoad}
                    onRoomClick={handleRoomClick}
                    onShowEquipmentsChange={undefined}
                    onShowRoomsChange={undefined}
                    onShowTableFiguresChange={undefined}
                    onTableFigureClick={handleTableFigureClick}
                    onZoomChange={setCanvasZoom}
                  />
                </div>

                {/* Table Figure Table */}
                {tableFigureData.columns && tableFigureData.records && (
                  <div className="bg-background-white rounded-lg shadow-sm">
                    <div className="p-4 md:p-6">
                      <button
                        className="flex justify-between items-center w-full mb-4"
                        onClick={() =>
                          setIsTableFigureTableExpanded(
                            !isTableFigureTableExpanded,
                          )
                        }
                      >
                        <h3 className="text-lg font-semibold">
                          {t("tableFigureData")}
                        </h3>
                        <svg
                          className={`w-6 h-6 transform transition-transform ${
                            isTableFigureTableExpanded ? "rotate-180" : ""
                          }`}
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            d="M19 9l-7 7-7-7"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                          />
                        </svg>
                      </button>
                      {isTableFigureTableExpanded && renderTableFigureTable()}
                    </div>
                  </div>
                )}
              </div>

              {/* Right Column (1/4) - Related Data */}
              <div className="col-span-1 space-y-6">
                {/* Related Drawing */}
                <div className="bg-white p-4 rounded-lg shadow-sm">
                  <h4 className="text-sm font-semibold mb-3">
                    {t("relatedDrawing")}
                  </h4>
                  {relatedDataLoading ? (
                    <div className="flex justify-center py-4">
                      <LoadingIndicator size="sm" />
                    </div>
                  ) : relatedDrawing ? (
                    <Link
                      className="text-main-primary underline text-sm hover:text-main-primary-dark"
                      href={`/jobs/${jobId}/generations/${generationId}/drawing/${relatedDrawing.drawing?.id}?highlightIds=${relatedDrawing.id}`}
                    >
                      {relatedDrawing.drawing?.name || "—"}
                    </Link>
                  ) : (
                    <p className="text-sm text-gray-500">{tCommon("noData")}</p>
                  )}
                </div>

                {/* Related Equipment List */}
                <div className="bg-white p-4 rounded-lg shadow-sm">
                  <h4 className="text-sm font-semibold mb-3">
                    {t("relatedEquipmentList")}
                  </h4>
                  {relatedDataLoading ? (
                    <div className="flex justify-center py-4">
                      <LoadingIndicator size="sm" />
                    </div>
                  ) : relatedEquipments.length > 0 ? (
                    <ul className="space-y-2">
                      {relatedEquipments.map((item) => (
                        <li key={item.id}>
                          <Link
                            className="text-main-primary underline text-sm hover:text-main-primary-dark"
                            href={`/jobs/${jobId}/generations/${generationId}/equipments/${item.equipment?.id}`}
                          >
                            {item.equipment?.name || "—"}
                          </Link>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-sm text-gray-500">{tCommon("noData")}</p>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Table Figure Edit Modal */}
        <TableFigureEditModal
          figure={tableFigureData}
          isOpen={isEditModalOpen}
          onClose={handleEditModalClose}
          onSuccess={handleEditSuccess}
        />

        {/* Table Figure Delete Modal */}
        <TableFigureDeleteModal
          figure={tableFigureData}
          isOpen={isDeleteModalOpen}
          onClose={handleDeleteModalClose}
          onSuccess={handleDeleteSuccess}
        />
      </div>
    </GenerationStatusGuard>
  );
}

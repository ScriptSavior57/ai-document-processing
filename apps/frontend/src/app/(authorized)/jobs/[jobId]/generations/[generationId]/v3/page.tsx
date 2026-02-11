"use client";

import { useParams, useRouter, useSearchParams } from "next/navigation";
import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { motion, AnimatePresence } from "framer-motion";
import dynamic from "next/dynamic";
import { Input } from "@heroui/input";
import { Select, SelectItem } from "@heroui/react";

import {
  DrawingFigureExpandResponseType,
  DrawingRoomExpandResponseType,
  DrawingEquipmentExpandResponseType,
} from "@/types/relation-types";
import { useAuth } from "@/app/auth-context";
import {
  FileIcon,
  SetupIcon,
  ChevronDownIcon,
  ChevronUpIcon,
  TableIcon,
  RoomIcon,
  EquipmentIcon,
  SearchIcon,
} from "@/components/icons";
import { PrimaryButton } from "@/components/common/button";
import { Heading } from "@/components/common/heading";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { jobService } from "@/lib/services/job-service";
import { drawingService } from "@/lib/services/drawing-service";
import { drawingRoomApi } from "@/lib/services/drawing-room-service";
import { drawingFigureApi } from "@/lib/services/drawing-figure-service";
import { equipmentRelationService } from "@/lib/services/equipment-relation-service";
import { downloadService } from "@/lib/services/download-service";
import { drawingRelationService } from "@/lib/services/drawing-relation-service";
import { JobDetailedResponseType, GenerationStatus } from "@/types/job-types";
import { DrawingResponseType } from "@/types/drawing-types";
import { BuildingSimpleResponseType } from "@/types/building-types";
import { StatusLabel } from "@/components/common/status-label";
import LoadingIndicator from "@/components/common/loading-indicator";
import JobSetupModal from "@/components/modals/edit/JobSetupModal";
// import { Canvas } from "@/components/common/canvas";
import { TableFigureHalfPane, CanvasV3 } from "@/components/v3";
import { TableFigureTooltip } from "@/components/common/TableFigureTooltip";

const RoomDetail = dynamic(() => import("@/components/v3/RoomDetail"), {
  ssr: false,
});

const EquipmentDetail = dynamic(
  () => import("@/components/v3/EquipmentDetail"),
  { ssr: false },
);

const NewRoomModal = dynamic(
  () => import("@/components/modals/create/NewRoomModal"),
  { ssr: false },
);

const ArrowUpRightIcon = ({ className }: { className?: string }) => (
  <svg
    className={className}
    fill="none"
    height="16"
    stroke="currentColor"
    strokeLinecap="round"
    strokeLinejoin="round"
    strokeWidth="2"
    viewBox="0 0 24 24"
    width="16"
    xmlns="http://www.w3.org/2000/svg"
  >
    <path d="M7 17L17 7M17 7H7M17 7V17" />
  </svg>
);

const JobDetailCard: React.FC<{
  job: JobDetailedResponseType | null;
  generationStatus: GenerationStatus;
  jobId: string;
  generationId: string;
  onSetupClick: () => void;
  isAdmin: boolean;
  isCollapsed: boolean;
  onToggleCollapse: () => void;
}> = ({
  generationId,
  generationStatus,
  isAdmin,
  job,
  jobId,
  onSetupClick,
  isCollapsed,
  onToggleCollapse,
}) => {
  const { t } = useTranslation("jobs");
  const router = useRouter();
  const { user, isAdmin: checkIsAdmin, isManager, isEditor } = useAuth();

  if (!job) {
    return null;
  }

  const {
    name,
    jobCode,
    jvmClientCode,
    clientName,
    buildings,
    pjcUsers,
    jobPjcUsers,
    staffUsers,
  } = job;

  const handlePreview = () => {
    // TODO: Implement preview functionality
  };

  const handleDownloadSummary = () => {
    router.push(`/jobs/${jobId}/generations/${generationId}/summary`);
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

  const detailItems = [
    { label: t("jobs:detail.card.name"), value: name },
    {
      label: t("jobs:detail.card.jobCode"),
      value: jobCode || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.jvmClientCode"),
      value: jvmClientCode || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.clientName"),
      value: clientName || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.relatedBuildings"),
      value:
        (buildings || [])
          .map(
            (building: BuildingSimpleResponseType) =>
              building.name || `Building ${building.id.slice(0, 8)}`,
          )
          .join(", ") || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.generationStatus"),
      value: (
        <StatusLabel
          text={t(`jobs:generationStatus.${generationStatus}`)}
          type={getGenerationStatusType(generationStatus)}
        />
      ),
    },
    {
      label: t("jobs:detail.card.pjc"),
      value: (pjcUsers || []).join(", ") || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.jobPjc"),
      value:
        (jobPjcUsers || []).join(", ") || t("jobs:detail.card.notAvailable"),
    },
    {
      label: t("jobs:detail.card.staff"),
      value:
        (staffUsers || []).length > 0 ? (staffUsers || []).join(", ") : "N/A",
    },
  ];

  // Setup button visibility logic based on user role and job-user relation type
  const shouldShowSetupButton = () => {
    if (!user) return false;

    // ADMINISTRATOR: hide setup button
    if (checkIsAdmin()) return false;

    // MANAGER with PJC relation: show setup button
    if (isManager() && job?.currentUserRelationType === "PJC") return true;

    // EDITOR with JOB_PJC relation AND isJobPjc flag: show setup button
    if (
      isEditor() &&
      job?.currentUserRelationType === "JOB_PJC" &&
      job?.isJobPjc === true
    )
      return true;

    // EDITOR with STAFF relation: hide setup button
    if (isEditor() && job?.currentUserRelationType === "STAFF") return false;

    // Default: hide setup button
    return false;
  };

  const canSetup = shouldShowSetupButton();

  return (
    <div className="bg-white p-6 rounded-lg w-full mb-4">
      <button
        className="flex justify-between items-center w-full mb-4 cursor-pointer"
        onClick={onToggleCollapse}
      >
        <Heading title={t("detail.card.title")} />
        {isCollapsed ? (
          <ChevronDownIcon className="w-6 h-6 text-text-grey" />
        ) : (
          <ChevronUpIcon className="w-6 h-6 text-text-grey" />
        )}
      </button>
      <div className="border-b mb-4" />
      {!isCollapsed && (
        <div className="flex flex-col mt-4">
          <div className="space-y-4 p-4 mb-6">
            {detailItems.map((item) => (
              <div key={item.label} className="flex items-center">
                <p className="w-48 text-body-m text-text-grey">{item.label}</p>
                <div className="text-body-m-bold text-text-black">
                  {item.value}
                </div>
              </div>
            ))}
          </div>

          <div className="w-full flex justify-between">
            <div className="flex space-x-3">
              {!isAdmin && (
                <PrimaryButton
                  disabled={
                    generationStatus === "running" ||
                    generationStatus === "success"
                  }
                  onClick={() => {
                    router.push(
                      `/jobs/${jobId}/generations/${generationId}/files`,
                    );
                  }}
                >
                  {t("jobs:detail.page.addFilesButton")}
                </PrimaryButton>
              )}
              {canSetup && (
                <button
                  className="group flex items-center gap-2 px-4 py-2 border-2 border-main-primary bg-main-primary text-white rounded-lg hover:bg-white hover:text-main-primary transition-colors duration-200 font-medium"
                  onClick={onSetupClick}
                >
                  <SetupIcon className="w-5 h-5 transition-colors duration-200" />
                  {t("detail.card.setupButton")}
                </button>
              )}
            </div>
            <div className="flex space-x-3">
              {/* Preview button - hidden as requested */}
              {false && (
                <PrimaryButton
                  className="whitespace-nowrap"
                  onClick={handlePreview}
                >
                  {t("detail.card.previewButton")}
                </PrimaryButton>
              )}
              {/* Hide download summary button for admin users */}
              {!isAdmin && (
                <PrimaryButton
                  className={`px-8 ml-auto ${generationStatus !== "success" ? "cursor-not-allowed" : ""}`}
                  disabled={generationStatus !== "success"}
                  onClick={handleDownloadSummary}
                >
                  {t("detail.card.downloadSummaryButton")}
                </PrimaryButton>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default function JobDetailPage() {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const { t } = useTranslation();
  const { t: tDiagrams } = useTranslation("diagrams");
  const { isAdmin } = useAuth();
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;
  const tableFigureId = searchParams.get("tableFigureId");
  const highlightIds = searchParams.get("highlightIds")?.split(",") || [];
  const drawingIdFromUrl = searchParams.get("drawingId");
  const [job, setJob] = useState<JobDetailedResponseType | null>(null);
  const [generationStatus, setGenerationStatus] =
    useState<GenerationStatus>("not_generated");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isSetupModalOpen, setIsSetupModalOpen] = useState(false);
  const [isJobDetailCollapsed, setIsJobDetailCollapsed] = useState(true);
  const [selectedDrawing, setSelectedDrawing] =
    useState<DrawingResponseType | null>(null);
  const [showAnalyzingResultPanel, setShowAnalyzingResultPanel] =
    useState(false);
  const [drawingsLoading, setDrawingsLoading] = useState(false);
  const [drawingSearchTerm, setDrawingSearchTerm] = useState<string>("");
  const [drawingTypeFilter, setDrawingTypeFilter] = useState<string>("");
  const [displayedDrawings, setDisplayedDrawings] = useState<
    DrawingResponseType[]
  >([]);
  const [drawingPage, setDrawingPage] = useState(1);
  const [drawingCountPerPage] = useState(20);
  const [drawingTotalCount, setDrawingTotalCount] = useState(0);
  const [hasMoreDrawings, setHasMoreDrawings] = useState(false);
  const [figureRelations, setFigureRelations] = useState<
    DrawingFigureExpandResponseType[]
  >([]);
  const [roomRelations, setRoomRelations] = useState<
    DrawingRoomExpandResponseType[]
  >([]);
  const [equipmentRelations, setEquipmentRelations] = useState<
    DrawingEquipmentExpandResponseType[]
  >([]);
  const [relationsLoading, setRelationsLoading] = useState(false);
  const [imageSrc, setImageSrc] = useState<string>("");
  const [imageLoading, setImageLoading] = useState(false);
  const [backgroundImageSize, setBackgroundImageSize] = useState({
    width: 1,
    height: 1,
  });
  const [canvasZoom, setCanvasZoom] = useState<"fit" | number>("fit");
  const [openPanel, setOpenPanel] = useState<
    "table-figure" | "room" | "equipment" | null
  >("room");
  const [isHalfPaneOpen, setIsHalfPaneOpen] = useState(false);
  const [selectedRoomId, setSelectedRoomId] = useState<string | null>(null);
  const [isRoomModalOpen, setIsRoomModalOpen] = useState(false);
  const [selectedEquipmentId, setSelectedEquipmentId] = useState<string | null>(
    null,
  );
  const [isEquipmentModalOpen, setIsEquipmentModalOpen] = useState(false);
  const [isNewRoomModalOpen, setIsNewRoomModalOpen] = useState(false);
  const [tableFigureSearchTerm, setTableFigureSearchTerm] =
    useState<string>("");
  const [roomSearchTerm, setRoomSearchTerm] = useState<string>("");
  const [equipmentSearchTerm, setEquipmentSearchTerm] = useState<string>("");
  const [selectedRelationId, setSelectedRelationId] = useState<string | null>(
    null,
  );

  // Filter relations by search terms
  const filteredFigureRelations = figureRelations.filter((relation) => {
    // Exclude relations where table-figure doesn't exist (deleted items)
    if (!relation.tableFigure) return false;
    
    if (!tableFigureSearchTerm) return true;
    const searchLower = tableFigureSearchTerm.toLowerCase();
    const name = relation.tableFigure?.name || "";

    return name.toLowerCase().includes(searchLower);
  });

  const filteredRoomRelations = roomRelations.filter((relation) => {
    // Exclude relations where room doesn't exist (deleted rooms)
    if (!relation.room) return false;
    
    if (!roomSearchTerm) return true;
    const searchLower = roomSearchTerm.toLowerCase();
    const name = relation.room?.name || "";

    return name.toLowerCase().includes(searchLower);
  });

  const filteredEquipmentRelations = equipmentRelations.filter((relation) => {
    // Exclude relations where equipment doesn't exist (deleted items)
    if (!relation.equipment) return false;
    
    if (!equipmentSearchTerm) return true;
    const searchLower = equipmentSearchTerm.toLowerCase();
    const name = relation.equipment?.name || "";

    return name.toLowerCase().includes(searchLower);
  });

  useEffect(() => {
    if (jobId) {
      setLoading(true);
      setError(null);
      // Fetch job details and generation status in parallel
      Promise.all([
        jobService.getJob(jobId),
        jobService.getJobGenerationStatus(jobId),
      ])
        .then(([jobData, statusData]) => {
          setJob(jobData);
          setGenerationStatus(statusData.status);
          // Fetch drawings after job data is loaded
          fetchDrawings(true);
        })
        .catch((err) => {
          console.error("Failed to fetch job data", err);
          setError(err.message || t("jobs:detail.page.loadError"));
          // Set default status on error
          setGenerationStatus("not_generated");
        })
        .finally(() => {
          setLoading(false);
        });
    }
  }, [jobId]);

  // Control panel visibility based on generation status
  useEffect(() => {
    if (generationStatus === "success") {
      // If job is success: hide job detail panel, show analyzing result panel
      setIsJobDetailCollapsed(true);
      setShowAnalyzingResultPanel(true);
    } else {
      // If job is not success yet: show job detail panel, hide analyzing result panel
      setIsJobDetailCollapsed(false);
      setShowAnalyzingResultPanel(false);
    }
  }, [generationStatus]);

  // Fetch relations when selected drawing changes
  useEffect(() => {
    if (selectedDrawing) {
      fetchRelations(selectedDrawing.id);
    }
  }, [selectedDrawing]);

  // Fetch drawings when search term or type filter changes (with debounce effect)
  useEffect(() => {
    if (!jobId) return;

    const timeoutId = setTimeout(() => {
      setDrawingPage(1);
      setDisplayedDrawings([]);
      fetchDrawings(true);
    }, 300); // 300ms debounce

    return () => clearTimeout(timeoutId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [drawingSearchTerm, drawingTypeFilter, jobId]);

  // Cleanup blob URLs when component unmounts
  useEffect(() => {
    return () => {
      if (imageSrc && imageSrc.startsWith("blob:")) {
        URL.revokeObjectURL(imageSrc);
      }
    };
  }, [imageSrc]);

  // Handle URL sync for half-pane
  useEffect(() => {
    if (tableFigureId) {
      setIsHalfPaneOpen(true);
    } else {
      setIsHalfPaneOpen(false);
    }
  }, [tableFigureId]);

  // Sync drawing selection with URL
  useEffect(() => {
    if (drawingIdFromUrl && displayedDrawings.length > 0) {
      const drawingFromUrl = displayedDrawings.find(
        (drawing) => drawing.id === drawingIdFromUrl,
      );

      if (drawingFromUrl && selectedDrawing?.id !== drawingFromUrl.id) {
        setSelectedDrawing(drawingFromUrl);
        fetchDrawingImage(drawingFromUrl.id);
      }
    }
  }, [drawingIdFromUrl, displayedDrawings]);

  // Prevent body scroll when half-pane is open and preserve scroll position
  useEffect(() => {
    if (isHalfPaneOpen) {
      // Save current scroll position
      const scrollY = window.scrollY;

      document.body.style.position = "fixed";
      document.body.style.top = `-${scrollY}px`;
      document.body.style.width = "100%";
    } else {
      // Restore scroll position
      const scrollY = document.body.style.top;

      document.body.style.position = "";
      document.body.style.top = "";
      document.body.style.width = "";
      window.scrollTo(0, parseInt(scrollY || "0") * -1);
    }

    return () => {
      document.body.style.position = "";
      document.body.style.top = "";
      document.body.style.width = "";
    };
  }, [isHalfPaneOpen]);

  // Auto-cancel highlight after 10 seconds
  useEffect(() => {
    if (highlightIds && highlightIds.length > 0 && highlightIds[0]) {
      const timeoutId = setTimeout(() => {
        // Clear highlightIds from URL
        const newSearchParams = new URLSearchParams(searchParams as any);

        newSearchParams.delete("highlightIds");
        const queryString = newSearchParams.toString();

        router.push(
          `/jobs/${jobId}/generations/${generationId}/v3${queryString ? `?${queryString}` : ""}`,
          { scroll: false },
        );
      }, 10000); // 10 seconds

      return () => clearTimeout(timeoutId);
    }
  }, [highlightIds, jobId, generationId, router, searchParams]);

  const breadcrumbItems = [
    { title: t("jobs:detail.page.breadcrumbBase"), path: "/" },
    {
      title: job?.name || t("jobs:detail.page.loadingJob"),
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
  ];

  const handleSetupClick = () => {
    setIsSetupModalOpen(true);
  };

  const handleSetupModalClose = () => {
    setIsSetupModalOpen(false);
  };

  const handleJobDetailToggle = () => {
    setIsJobDetailCollapsed(!isJobDetailCollapsed);
  };

  // Fetch drawings for the job
  const fetchDrawings = async (resetPage = false) => {
    if (!jobId) return;

    setDrawingsLoading(true);
    try {
      const pageToFetch = resetPage ? 1 : drawingPage;
      const response = await drawingService.getDrawings({
        jobId,
        page: pageToFetch,
        countPerPage: drawingCountPerPage,
        search: drawingSearchTerm?.trim() || undefined,
        type: drawingTypeFilter || undefined,
      });

      const newDrawings = response.items || [];

      if (resetPage) {
        // Reset: replace all drawings
        setDisplayedDrawings(newDrawings);
        setDrawingPage(1);

        // Select drawing based on URL or default to first
        if (newDrawings.length > 0) {
          const urlDrawingId = new URLSearchParams(window.location.search).get(
            "drawingId",
          );
          const drawingToSelect = urlDrawingId
            ? newDrawings.find((d) => d.id === urlDrawingId) || newDrawings[0]
            : newDrawings[0];

          setSelectedDrawing(drawingToSelect);
          fetchDrawingImage(drawingToSelect.id);

          // Update URL if not already set or different
          if (urlDrawingId !== drawingToSelect.id) {
            const newSearchParams = new URLSearchParams(window.location.search);

            newSearchParams.set("drawingId", drawingToSelect.id);
            const queryString = newSearchParams.toString();

            router.push(
              `/jobs/${jobId}/generations/${generationId}/v3?${queryString}`,
              { scroll: false },
            );
          }
        }
      } else {
        // Append: add to existing drawings
        setDisplayedDrawings((prev) => [...prev, ...newDrawings]);
      }

      // Update pagination meta
      setDrawingTotalCount(response.meta?.totalCount || 0);
      const totalPages = response.meta?.totalPages || 0;

      setHasMoreDrawings(pageToFetch < totalPages);
    } catch (error) {
      console.error("Failed to fetch drawings:", error);
    } finally {
      setDrawingsLoading(false);
    }
  };

  // Load more drawings
  const loadMoreDrawings = async () => {
    const nextPage = drawingPage + 1;

    setDrawingPage(nextPage);

    if (!jobId) return;

    setDrawingsLoading(true);
    try {
      const response = await drawingService.getDrawings({
        jobId,
        page: nextPage,
        countPerPage: drawingCountPerPage,
        search: drawingSearchTerm?.trim() || undefined,
        type: drawingTypeFilter || undefined,
      });

      const newDrawings = response.items || [];

      // Append: add to existing drawings
      setDisplayedDrawings((prev) => [...prev, ...newDrawings]);

      // Update pagination meta
      setDrawingTotalCount(response.meta?.totalCount || 0);
      const totalPages = response.meta?.totalPages || 0;

      setHasMoreDrawings(nextPage < totalPages);
    } catch (error) {
      console.error("Failed to fetch more drawings:", error);
    } finally {
      setDrawingsLoading(false);
    }
  };

  // Fetch relations for selected drawing
  const fetchRelations = async (drawingId: string) => {
    setRelationsLoading(true);
    try {
      const [figureResponse, roomResponse, equipmentResponse] =
        await Promise.all([
          drawingFigureApi.getDrawingFigure({ drawingId, fetchAll: true }),
          drawingRoomApi.getDrawingRoom({ drawingId, fetchAll: true }),
          equipmentRelationService.getDrawingEquipments({
            drawingId,
            fetchAll: true,
          }),
        ]);

      setFigureRelations(figureResponse.items || []);
      setRoomRelations(
        (roomResponse.items || []).sort((a, b) => {
          const aId =
            typeof a.id === "number" ? a.id : parseInt(a.id || "0", 10);
          const bId =
            typeof b.id === "number" ? b.id : parseInt(b.id || "0", 10);

          return bId - aId;
        }),
      );
      setEquipmentRelations(equipmentResponse.items || []);

      // Set background image size from relation data
      const bgImageSize = figureResponse.items?.[0]?.backgroundImageSize ??
        equipmentResponse.items?.[0]?.backgroundImageSize ??
        roomResponse.items?.[0]?.backgroundImageSize ?? {
          width: 1920,
          height: 1080,
        };

      if (bgImageSize && bgImageSize.width && bgImageSize.height) {
        setBackgroundImageSize({
          width: bgImageSize.width,
          height: bgImageSize.height,
        });
      }
    } catch (error) {
      console.error("Failed to fetch relations:", error);
    } finally {
      setRelationsLoading(false);
    }
  };

  const handleDrawingSelect = (drawing: DrawingResponseType) => {
    setSelectedDrawing(drawing);
    fetchRelations(drawing.id);
    fetchDrawingImage(drawing.id);

    // Update URL with selected drawing ID
    const newSearchParams = new URLSearchParams(searchParams as any);

    newSearchParams.set("drawingId", drawing.id);
    const queryString = newSearchParams.toString();

    router.push(
      `/jobs/${jobId}/generations/${generationId}/v3?${queryString}`,
      { scroll: false },
    );
  };

  // Fetch drawing image
  const fetchDrawingImage = async (drawingId: string) => {
    if (!jobId || !drawingId) return;

    setImageLoading(true);
    try {
      const thumbnailPath = `${jobId}/extracted/drawings/thumbnails/${drawingId}.png`;
      const blob = await downloadService.getThumbnailBlob(thumbnailPath);
      const blobUrl = URL.createObjectURL(blob);

      setImageSrc(blobUrl);
    } catch (error) {
      console.error("Failed to fetch drawing image:", error);
      setImageSrc("");
    } finally {
      setImageLoading(false);
    }
  };

  // Handle polygon edit
  const handleEditPolygon = async (
    relationId: string,
    type: "table-figure" | "equipment" | "room",
    newPoints: number[],
  ) => {
    try {
      if (type === "table-figure") {
        await drawingRelationService.updateFigurePolygon(relationId, newPoints);
      } else if (type === "equipment") {
        // Find the equipment relation to get drawingId and equipmentId
        const equipmentRelation = equipmentRelations.find(
          (rel) => rel.id === relationId,
        );

        if (!equipmentRelation) {
          throw new Error("Equipment relation not found");
        }

        if (!equipmentRelation.drawingId || !equipmentRelation.equipmentId) {
          console.error(
            "Equipment relation missing required fields:",
            equipmentRelation,
          );
          throw new Error(
            "Equipment relation is missing drawingId or equipmentId",
          );
        }

        await drawingRelationService.updateEquipmentPolygon(
          relationId,
          newPoints,
          equipmentRelation.drawingId,
          equipmentRelation.equipmentId,
        );
      } else if (type === "room") {
        await drawingRelationService.updateRoomPolygon(relationId, newPoints);
      }

      // Refresh relations after successful update
      if (selectedDrawing) {
        await fetchRelations(selectedDrawing.id);
      }
    } catch (error) {
      console.error("Failed to update polygon:", error);
      throw error; // Re-throw to show error in UI
    }
  };

  // Handle polygon delete
  const handleDeletePolygon = async (
    relationId: string,
    type: "figure" | "equipment" | "room",
  ) => {
    try {
      await drawingRelationService.deleteBBox(relationId, type);

      // Refresh relations after successful deletion
      if (selectedDrawing) {
        await fetchRelations(selectedDrawing.id);
      }
    } catch (error) {
      console.error("Failed to delete polygon:", error);
      throw error; // Re-throw to show error in UI
    }
  };

  // Handle highlight item
  const handleHighlightItem = (itemId: string) => {
    const newSearchParams = new URLSearchParams(searchParams as any);

    newSearchParams.set("highlightIds", itemId);
    router.push(
      `/jobs/${jobId}/generations/${generationId}/v3?${newSearchParams.toString()}`,
      { scroll: false },
    );
  };

  // Handle polygon selection from canvas
  const handlePolygonSelect = (relationId: string | null) => {
    setSelectedRelationId(relationId);

    // Auto-open the appropriate panel based on the selected relation type
    if (relationId) {
      const figureRelation = figureRelations.find((r) => r.id === relationId);
      const roomRelation = roomRelations.find((r) => r.id === relationId);
      const equipmentRelation = equipmentRelations.find(
        (r) => r.id === relationId,
      );

      if (figureRelation) {
        setOpenPanel("table-figure");
      } else if (roomRelation) {
        setOpenPanel("room");
      } else if (equipmentRelation) {
        setOpenPanel("equipment");
      }
    }
  };

  // Handle table-figure click to open half-pane
  const handleTableFigureClick = (figureId: string) => {
    const newSearchParams = new URLSearchParams(searchParams as any);

    newSearchParams.set("tableFigureId", figureId);
    router.push(
      `/jobs/${jobId}/generations/${generationId}/v3?${newSearchParams.toString()}`,
      { scroll: false },
    );
  };

  // Handle half-pane close
  const handleHalfPaneClose = () => {
    const newSearchParams = new URLSearchParams(searchParams as any);

    newSearchParams.delete("tableFigureId");
    const queryString = newSearchParams.toString();

    router.push(
      `/jobs/${jobId}/generations/${generationId}/v3${queryString ? `?${queryString}` : ""}`,
      { scroll: false },
    );
  };

  // Check if file manage button should be enabled
  // const isFileManageEnabled = generationStatus === "not_generated";

  // Loading state
  if (loading) {
    return (
      <div className="p-6">
        <div className="flex justify-center items-center py-20">
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500">{t("common:loading")}</div>
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div className="p-6">
        <div className="flex flex-col items-center justify-center py-20 space-y-4">
          <div className="text-danger text-center">
            <h2 className="text-xl font-semibold">{t("common:error")}</h2>
            <p className="text-sm mt-2">{error}</p>
          </div>
          <PrimaryButton onClick={() => window.location.reload()}>
            {t("common:retry")}
          </PrimaryButton>
        </div>
      </div>
    );
  }

  return (
    <>
      <div className="flex flex-col">
        <div className="flex justify-between items-center mb-6">
          <div className="flex flex-col gap-y-2">
            <Heading
              icon={<FileIcon className="text-main-primary" />}
              title={t("jobs:detail.page.title")}
            />
            <Breadcrumb crumbs={breadcrumbItems} />
          </div>
        </div>

        <JobDetailCard
          generationId={generationId}
          generationStatus={generationStatus}
          isAdmin={isAdmin()}
          isCollapsed={isJobDetailCollapsed}
          job={job}
          jobId={jobId}
          onSetupClick={handleSetupClick}
          onToggleCollapse={handleJobDetailToggle}
        />

        {/* New Layout: 3 columns (1:3:1 ratio) - fixed layout */}
        {!isAdmin() && showAnalyzingResultPanel && (
          <div className="relative">
            <div className="grid grid-cols-5 gap-3 h-[calc(100vh-6rem)]">
              {/* Left Column - Drawing List (1 share) */}
              <div className="col-span-1 bg-white py-8 px-4 rounded-lg flex flex-col h-[calc(100vh-6rem)] gap-4">
                <div className="h-6">
                  <h3 className="text-heading-h5 text-text-black flex-shrink-0">
                    {t("navigation:drawingList")}
                  </h3>
                </div>
                {/* Search Input */}
                <div className="flex-shrink-0">
                  <Input
                    className="w-full"
                    placeholder={
                      t("common:searchByIdOrName") || "Search by ID or name..."
                    }
                    size="sm"
                    startContent={<SearchIcon className="text-gray-400" />}
                    value={drawingSearchTerm}
                    variant="bordered"
                    onValueChange={setDrawingSearchTerm}
                  />
                </div>
                {/* Type Filter */}
                <div className="flex-shrink-0">
                  <Select
                    className="w-full"
                    placeholder={tDiagrams("allTypes")}
                    selectedKeys={drawingTypeFilter ? [drawingTypeFilter] : []}
                    size="sm"
                    variant="bordered"
                    onChange={(e) => setDrawingTypeFilter(e.target.value)}
                  >
                    <SelectItem key="">
                      {tDiagrams("allTypes")}
                    </SelectItem>
                    <SelectItem key="design">
                      {tDiagrams("types.design")}
                    </SelectItem>
                    <SelectItem key="structure">
                      {tDiagrams("types.structure")}
                    </SelectItem>
                    <SelectItem key="electrical">
                      {tDiagrams("types.electrical")}
                    </SelectItem>
                    <SelectItem key="mechanical">
                      {tDiagrams("types.mechanical")}
                    </SelectItem>
                    <SelectItem key="other">
                      {tDiagrams("types.other")}
                    </SelectItem>
                  </Select>
                </div>
                {drawingsLoading ? (
                  <div className="flex justify-center items-center flex-1">
                    <LoadingIndicator size="md" />
                  </div>
                ) : (
                  <div className="flex flex-col gap-2 flex-1 min-h-0">
                    <div className="space-y-2 flex-1 overflow-y-auto min-h-0">
                      {displayedDrawings.length > 0 ? (
                        displayedDrawings.map((drawing) => (
                          <button
                            key={drawing.id}
                            className={`w-full text-left p-3 rounded-lg border transition-colors ${
                              selectedDrawing?.id === drawing.id
                                ? "bg-main-primary text-white border-main-primary"
                                : "bg-white text-text-black border-border hover:bg-gray-50"
                            }`}
                            onClick={() => handleDrawingSelect(drawing)}
                          >
                            <div className="flex items-center justify-between gap-2">
                              <div
                                className={`text-body-s-bold truncate flex-1 ${
                                  !drawing.name ||
                                  drawing.name.trim() === "" ||
                                  drawing.name.toLowerCase() === "empty"
                                    ? selectedDrawing?.id === drawing.id
                                      ? "text-white/70"
                                      : "text-text-grey"
                                    : ""
                                }`}
                              >
                                {drawing.name || "Untitled"}
                              </div>
                              {drawing.uploadedDrawingType && (
                                <div
                                  className={`text-body-xs px-3 py-1 rounded-full border whitespace-nowrap ${
                                    selectedDrawing?.id === drawing.id
                                      ? "bg-white/20 text-white border-white/30"
                                      : "bg-gray-100 text-text-grey border-border"
                                  }`}
                                >
                                  {tDiagrams(
                                    `types.${drawing.uploadedDrawingType}`,
                                  )}
                                </div>
                              )}
                            </div>
                          </button>
                        ))
                      ) : (
                        <div className="text-center text-gray-500 py-8">
                          {drawingSearchTerm
                            ? t("common:noSearchResults") || "No results found"
                            : t("common:noData")}
                        </div>
                      )}
                    </div>
                    {displayedDrawings.length > 0 && (
                      <div className="flex-shrink-0 pt-2 border-t border-border">
                        <div className="text-center text-body-xs text-text-grey mb-2">
                          {t("common:showing") || "Showing"}{" "}
                          {displayedDrawings.length} {t("common:of") || "of"}{" "}
                          {drawingTotalCount}
                        </div>
                        {hasMoreDrawings && (
                          <PrimaryButton
                            className="w-full"
                            disabled={drawingsLoading}
                            onClick={loadMoreDrawings}
                          >
                            {drawingsLoading
                              ? t("common:loading") || "Loading..."
                              : t("common:loadMore") || "Load More"}
                          </PrimaryButton>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* Middle Column - Drawing Preview Panel (3 shares) */}
              <div className="col-span-3 flex flex-col h-[calc(100vh-6rem)]">
                {imageLoading ? (
                  <div className="bg-white p-6 rounded-lg flex flex-col h-full">
                    <div className="flex justify-between items-center mb-4 flex-shrink-0">
                      <h3 className="text-heading-h5 text-text-black">
                        {t("common:preview")}
                      </h3>
                    </div>
                    <div className="border border-border rounded-lg flex-1 flex items-center justify-center min-h-0">
                      <div className="flex flex-col items-center space-y-4">
                        <LoadingIndicator size="lg" />
                        <div className="text-gray-500">
                          {t("common:loading")}
                        </div>
                      </div>
                    </div>
                  </div>
                ) : selectedDrawing && imageSrc ? (
                  <div className="bg-white p-6 rounded-lg flex flex-col h-full">
                    {/* Preview Panel Header */}
                    <div className="flex justify-between items-center mb-4 flex-shrink-0">
                      <h3 className="text-heading-h5 text-text-black">
                        {t("common:preview")}
                      </h3>

                      {/* Zoom Controls */}
                      <div className="flex items-center gap-2">
                        <span className="text-body-s-bold text-text-grey">
                          {t("common:zoom")}:
                        </span>
                        <span className="min-w-[80px] text-center text-body-s bg-background-white border border-border px-2 py-1 rounded text-text-black">
                          {canvasZoom === "fit"
                            ? "100%"
                            : `${Math.round(canvasZoom * 100)}%`}
                        </span>
                        <div className="text-body-s text-text-grey">
                          {canvasZoom === "fit"
                            ? t("common:doubleClickToZoom")
                            : t("common:doubleClickToFit")}
                        </div>
                      </div>
                    </div>

                    {/* Preview Content - Fixed height with scrollable canvas */}
                    <div className="border border-border rounded-lg flex-1 min-h-0 overflow-hidden">
                      {/* <Canvas
                        altText={`Preview of ${selectedDrawing.name}`}
                        backgroundImage={imageSrc}
                        backgroundImageSize={backgroundImageSize}
                        className="w-full h-full"
                        equipmentShapes={equipmentRelations}
                        isLoading={imageLoading}
                        roomShapes={roomRelations}
                        showEquipments={showEquipments}
                        showRooms={showRooms}
                        showTableFigures={showTableFigures}
                        tableFigureShapes={figureRelations}
                        zoom={canvasZoom}
                        onDeletePolygon={handleDeletePolygon}
                        onEditPolygon={handleEditPolygon}
                        onImageLoad={() => {}}
                        onShowEquipmentsChange={setShowEquipments}
                        onShowRoomsChange={setShowRooms}
                        onShowTableFiguresChange={setShowTableFigures}
                        onZoomChange={setCanvasZoom}
                      /> */}
                      <CanvasV3
                        backgroundImage={imageSrc}
                        backgroundImageSize={backgroundImageSize}
                        equipmentShapes={equipmentRelations}
                        highlightIds={highlightIds}
                        roomShapes={roomRelations}
                        tableFigureShapes={figureRelations}
                        zoom={canvasZoom}
                        onDeletePolygon={handleDeletePolygon}
                        onOpenEquipment={(equipment) => {
                          if (equipment.equipmentId) {
                            setSelectedEquipmentId(equipment.equipmentId);
                            setIsEquipmentModalOpen(true);
                          }
                        }}
                        onOpenRoom={(room) => {
                          if (room.roomId) {
                            setSelectedRoomId(room.roomId);
                            setIsRoomModalOpen(true);
                          }
                        }}
                        onOpenTableFigure={(figure) => {
                          if (figure.tableFigure?.id) {
                            handleTableFigureClick(figure.tableFigure.id);
                          }
                        }}
                        onPolygonSelect={handlePolygonSelect}
                        onUpdatePolygon={handleEditPolygon}
                        onZoomChange={setCanvasZoom}
                      />
                    </div>
                  </div>
                ) : (
                  <div className="bg-white p-6 rounded-lg flex flex-col h-full">
                    <div className="flex justify-between items-center mb-4 flex-shrink-0">
                      <h3 className="text-heading-h5 text-text-black">
                        {t("common:preview")}
                      </h3>
                    </div>
                    <div className="border border-border rounded-lg flex-1 flex items-center justify-center min-h-0">
                      <div className="text-gray-500 text-center">
                        <div>{t("common:noImage")}</div>
                        {selectedDrawing && (
                          <div className="text-sm mt-2">
                            {selectedDrawing.name}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}
              </div>

              {/* Right Column - Accordion Panels (1 share) */}
              <div className="col-span-1 flex flex-col h-[calc(100vh-6rem)] gap-2">
                {/* Room Panel */}
                <div
                  className={`bg-white rounded-lg flex flex-col ${openPanel === "room" ? "flex-1 min-h-0" : "flex-shrink-0"}`}
                >
                  <div className="w-full flex items-center justify-between p-4 flex-shrink-0">
                    <button
                      className="flex items-center gap-2 hover:bg-gray-50 flex-1"
                      onClick={() =>
                        setOpenPanel(openPanel === "room" ? null : "room")
                      }
                    >
                      <RoomIcon className="text-main-primary" size={20} />
                      <span className="text-body-m-bold text-text-black">
                        {t("jobs:roomListPage")}
                      </span>
                    </button>
                    <div className="flex items-center gap-2">
                      <button
                        className="p-1 hover:bg-gray-100 rounded"
                        title={t("common:addNew") || "Add new"}
                        onClick={() =>
                          selectedDrawing && setIsNewRoomModalOpen(true)
                        }
                      >
                        <svg
                          className="w-5 h-5 text-main-primary"
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            d="M12 4v16m8-8H4"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                          />
                        </svg>
                      </button>
                      <button
                        onClick={() =>
                          setOpenPanel(openPanel === "room" ? null : "room")
                        }
                      >
                        {openPanel === "room" ? (
                          <ChevronUpIcon className="w-5 h-5" />
                        ) : (
                          <ChevronDownIcon className="w-5 h-5" />
                        )}
                      </button>
                    </div>
                  </div>
                  {openPanel === "room" && (
                    <div className="p-4 pt-0 flex-1 flex flex-col overflow-hidden min-h-0">
                      {/* Search Input */}
                      <div className="flex-shrink-0 mb-3">
                        <Input
                          className="w-full"
                          placeholder={
                            t("common:searchByIdOrName") ||
                            "Search by ID or name..."
                          }
                          size="sm"
                          startContent={
                            <SearchIcon className="text-gray-400" />
                          }
                          value={roomSearchTerm}
                          variant="bordered"
                          onValueChange={setRoomSearchTerm}
                        />
                      </div>
                      {relationsLoading ? (
                        <div className="flex justify-center items-center py-8">
                          <LoadingIndicator size="md" />
                        </div>
                      ) : filteredRoomRelations &&
                        filteredRoomRelations.length > 0 ? (
                        <div className="flex flex-wrap gap-2 overflow-y-auto">
                          {filteredRoomRelations.map((relation) => {
                            const isSelected = selectedRelationId === relation.id;

                            return (
                              <div
                                key={relation.id}
                                ref={(el) => {
                                  // Scroll to selected item
                                  if (isSelected && el) {
                                    el.scrollIntoView({
                                      behavior: "smooth",
                                      block: "center",
                                    });
                                  }
                                }}
                                className={`flex items-center gap-1 px-3 py-1.5 rounded text-body-xs text-text-black cursor-pointer ${
                                  isSelected
                                    ? "bg-yellow-200 hover:bg-yellow-300 ring-2 ring-yellow-400"
                                    : "bg-gray-100 hover:bg-gray-200"
                                }`}
                                role="button"
                                tabIndex={0}
                                onClick={() =>
                                  relation.id && handleHighlightItem(relation.id)
                                }
                                onKeyDown={(e) => {
                                  if (e.key === "Enter" || e.key === " ") {
                                    relation.id &&
                                      handleHighlightItem(relation.id);
                                  }
                                }}
                              >
                                <span className="truncate max-w-[120px]">
                                  {relation.room?.name || "Untitled"}
                                </span>
                                <button
                                  className="hover:bg-gray-300 rounded p-0.5"
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    if (relation.room?.id) {
                                      setSelectedRoomId(relation.room.id);
                                      setIsRoomModalOpen(true);
                                    }
                                  }}
                                >
                                  <ArrowUpRightIcon className="w-3 h-3 flex-shrink-0" />
                                </button>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <div className="text-center text-gray-500 py-8 text-body-xs">
                          {roomSearchTerm
                            ? t("common:noSearchResults") || "No results found"
                            : t("common:noData")}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* Table-Figure Panel */}
                <div
                  className={`bg-white rounded-lg flex flex-col ${openPanel === "table-figure" ? "flex-1 min-h-0" : "flex-shrink-0"}`}
                >
                  <button
                    className="w-full flex items-center justify-between p-4 hover:bg-gray-50 flex-shrink-0"
                    onClick={() =>
                      setOpenPanel(
                        openPanel === "table-figure" ? null : "table-figure",
                      )
                    }
                  >
                    <div className="flex items-center gap-2">
                      <TableIcon className="text-main-primary" size={20} />
                      <span className="text-body-m-bold text-text-black">
                        {t("jobs:figureListPage")}
                      </span>
                    </div>
                    {openPanel === "table-figure" ? (
                      <ChevronUpIcon className="w-5 h-5" />
                    ) : (
                      <ChevronDownIcon className="w-5 h-5" />
                    )}
                  </button>
                  {openPanel === "table-figure" && (
                    <div className="p-4 pt-0 flex-1 flex flex-col overflow-hidden min-h-0">
                      {/* Search Input */}
                      <div className="flex-shrink-0 mb-3">
                        <Input
                          className="w-full"
                          placeholder={
                            t("common:searchByIdOrName") ||
                            "Search by ID or name..."
                          }
                          size="sm"
                          startContent={
                            <SearchIcon className="text-gray-400" />
                          }
                          value={tableFigureSearchTerm}
                          variant="bordered"
                          onValueChange={setTableFigureSearchTerm}
                        />
                      </div>
                      {relationsLoading ? (
                        <div className="flex justify-center items-center py-8">
                          <LoadingIndicator size="md" />
                        </div>
                      ) : filteredFigureRelations &&
                        filteredFigureRelations.length > 0 ? (
                        <div className="flex flex-wrap gap-2 overflow-y-auto">
                          {filteredFigureRelations.map((relation) => {
                            const isSelected = selectedRelationId === relation.id;

                            return relation.tableFigure?.id ? (
                              <TableFigureTooltip
                                key={relation.id}
                                jobId={jobId}
                                tableFigureId={relation.tableFigure.id}
                                tableFigureName={relation.tableFigure.name}
                              >
                                <button
                                  ref={(el) => {
                                    // Scroll to selected item
                                    if (isSelected && el) {
                                      el.scrollIntoView({
                                        behavior: "smooth",
                                        block: "center",
                                      });
                                    }
                                  }}
                                  className={`flex items-center gap-1 px-3 py-1.5 rounded text-body-xs text-text-black ${
                                    isSelected
                                      ? "bg-yellow-200 hover:bg-yellow-300 ring-2 ring-yellow-400"
                                      : "bg-gray-100 hover:bg-gray-200"
                                  }`}
                                  onClick={() =>
                                    relation.id &&
                                    handleHighlightItem(relation.id)
                                  }
                                  onKeyDown={(e) => {
                                    if (e.key === "Enter" || e.key === " ") {
                                      relation.id &&
                                        handleHighlightItem(relation.id);
                                    }
                                  }}
                                >
                                  <span className="truncate max-w-[120px]">
                                    {relation.tableFigure?.name || "Untitled"}
                                  </span>
                                  <button
                                    className="hover:bg-gray-300 rounded p-0.5"
                                    onClick={(e) => {
                                      e.stopPropagation();
                                      relation.tableFigure?.id &&
                                        handleTableFigureClick(
                                          relation.tableFigure.id,
                                        );
                                    }}
                                  >
                                    <ArrowUpRightIcon className="w-3 h-3 flex-shrink-0" />
                                  </button>
                                </button>
                              </TableFigureTooltip>
                            ) : null;
                          })}
                        </div>
                      ) : (
                        <div className="text-center text-gray-500 py-8 text-body-xs">
                          {tableFigureSearchTerm
                            ? t("common:noSearchResults") || "No results found"
                            : t("common:noData")}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* Equipment Panel */}
                <div
                  className={`bg-white rounded-lg flex flex-col ${openPanel === "equipment" ? "flex-1 min-h-0" : "flex-shrink-0"}`}
                >
                  <button
                    className="w-full flex items-center justify-between p-4 hover:bg-gray-50 flex-shrink-0"
                    onClick={() =>
                      setOpenPanel(
                        openPanel === "equipment" ? null : "equipment",
                      )
                    }
                  >
                    <div className="flex items-center gap-2">
                      <EquipmentIcon className="text-main-primary" size={20} />
                      <span className="text-body-m-bold text-text-black">
                        {t("jobs:equipmentListPage")}
                      </span>
                    </div>
                    {openPanel === "equipment" ? (
                      <ChevronUpIcon className="w-5 h-5" />
                    ) : (
                      <ChevronDownIcon className="w-5 h-5" />
                    )}
                  </button>
                  {openPanel === "equipment" && (
                    <div className="p-4 pt-0 flex-1 flex flex-col overflow-hidden min-h-0">
                      {/* Search Input */}
                      <div className="flex-shrink-0 mb-3">
                        <Input
                          className="w-full"
                          placeholder={
                            t("common:searchByIdOrName") ||
                            "Search by ID or name..."
                          }
                          size="sm"
                          startContent={
                            <SearchIcon className="text-gray-400" />
                          }
                          value={equipmentSearchTerm}
                          variant="bordered"
                          onValueChange={setEquipmentSearchTerm}
                        />
                      </div>
                      {relationsLoading ? (
                        <div className="flex justify-center items-center py-8">
                          <LoadingIndicator size="md" />
                        </div>
                      ) : filteredEquipmentRelations &&
                        filteredEquipmentRelations.length > 0 ? (
                        <div className="flex flex-wrap gap-2 overflow-y-auto">
                          {filteredEquipmentRelations.map((relation) => {
                            const isSelected = selectedRelationId === relation.id;

                            return (
                              <div
                                key={relation.id}
                                ref={(el) => {
                                  // Scroll to selected item
                                  if (isSelected && el) {
                                    el.scrollIntoView({
                                      behavior: "smooth",
                                      block: "center",
                                    });
                                  }
                                }}
                                className={`flex items-center gap-1 px-3 py-1.5 rounded text-body-xs text-text-black cursor-pointer ${
                                  isSelected
                                    ? "bg-yellow-200 hover:bg-yellow-300 ring-2 ring-yellow-400"
                                    : "bg-gray-100 hover:bg-gray-200"
                                }`}
                                role="button"
                                tabIndex={0}
                                onClick={() =>
                                  relation.id && handleHighlightItem(relation.id)
                                }
                                onKeyDown={(e) => {
                                  if (e.key === "Enter" || e.key === " ") {
                                    relation.id &&
                                      handleHighlightItem(relation.id);
                                  }
                                }}
                              >
                                <span className="truncate max-w-[120px]">
                                  {relation.equipment?.name || "Untitled"}
                                </span>
                                <button
                                  className="hover:bg-gray-300 rounded p-0.5"
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    if (relation.equipmentId) {
                                      setSelectedEquipmentId(
                                        relation.equipmentId,
                                      );
                                      setIsEquipmentModalOpen(true);
                                    }
                                  }}
                                >
                                  <ArrowUpRightIcon className="w-3 h-3 flex-shrink-0" />
                                </button>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <div className="text-center text-gray-500 py-8 text-body-xs">
                          {equipmentSearchTerm
                            ? t("common:noSearchResults") || "No results found"
                            : t("common:noData")}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Half-pane overlay for table-figure details - Notion-style */}
            <AnimatePresence mode="wait">
              {isHalfPaneOpen && tableFigureId && (
                <>
                  {/* Backdrop overlay */}
                  <motion.div
                    key="backdrop"
                    animate={{ opacity: 1 }}
                    className="absolute inset-0 bg-black/20 z-40"
                    exit={{ opacity: 0 }}
                    initial={{ opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    onClick={handleHalfPaneClose}
                  />

                  {/* Half-pane sliding from right */}
                  <motion.div
                    key="half-pane"
                    animate={{ x: 0 }}
                    className="absolute top-0 right-0 h-full w-[45%] z-50 shadow-2xl"
                    exit={{ x: "100%" }}
                    initial={{ x: "100%" }}
                    transition={{
                      type: "spring",
                      stiffness: 400,
                      damping: 40,
                    }}
                  >
                    <TableFigureHalfPane
                      generationId={generationId}
                      jobId={jobId}
                      tableFigureId={tableFigureId}
                      onClose={handleHalfPaneClose}
                    />
                  </motion.div>
                </>
              )}
            </AnimatePresence>
          </div>
        )}
      </div>

      <JobSetupModal
        isOpen={isSetupModalOpen}
        job={job}
        onClose={handleSetupModalClose}
        onSuccess={() => {
          // Refresh job data after successful setup
          if (jobId) {
            jobService.getJob(jobId).then(setJob);
          }
        }}
      />

      <RoomDetail
        isOpen={isRoomModalOpen}
        roomId={selectedRoomId}
        onClose={() => {
          setIsRoomModalOpen(false);
          setSelectedRoomId(null);
        }}
        onSuccess={() => {
          // Refetch relations to update room list
          if (selectedDrawing) {
            fetchRelations(selectedDrawing.id);
          }
        }}
      />

      <EquipmentDetail
        equipmentId={selectedEquipmentId}
        isOpen={isEquipmentModalOpen}
        onClose={() => {
          setIsEquipmentModalOpen(false);
          setSelectedEquipmentId(null);
        }}
        onSuccess={() => {
          if (selectedDrawing) {
            fetchRelations(selectedDrawing.id);
          }
        }}
      />

      {selectedDrawing && (
        <NewRoomModal
          drawingId={selectedDrawing.id}
          generationId={generationId}
          isOpen={isNewRoomModalOpen}
          jobId={jobId}
          onClose={() => setIsNewRoomModalOpen(false)}
          onSuccess={() => {
            // Refetch relations to update room list
            if (selectedDrawing) {
              fetchRelations(selectedDrawing.id);
            }
          }}
        />
      )}
    </>
  );
}

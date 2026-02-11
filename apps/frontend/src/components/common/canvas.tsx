"use client";

import React, { useState, useRef, useEffect, useCallback } from "react";
import { useTranslation } from "react-i18next";
import { Stage, Layer, Image } from "react-konva";
import useImage from "use-image";

import { PreviewContainer } from "./preview-container";
import LoadingIndicator from "./loading-indicator";
import CanvasPolygonRenderer from "./canvas-polygon-renderer";

import {
  TableIconWhite,
  EquipmentIconWhite,
  RoomIconWhite,
} from "@/components/icons";
import {
  DrawingEquipmentExpandResponseType,
  DrawingFigureExpandResponseType,
  DrawingRoomExpandResponseType,
} from "@/types/relation-types";

// URLImage component using use-image hook as per Konva documentation
interface URLImageProps {
  src: string;
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  scaleX?: number;
  scaleY?: number;
}

const URLImage: React.FC<URLImageProps & { onLoad?: () => void }> = ({
  src,
  onLoad,
  ...rest
}) => {
  const [image] = useImage(src, "anonymous");

  // Call onLoad when image is loaded
  React.useEffect(() => {
    if (image && onLoad) {
      onLoad();
    }
  }, [image, onLoad]);

  return <Image image={image} {...rest} />;
};

interface CanvasProps {
  /** Background image source URL */
  backgroundImage: string;
  /** Background image dimensions */
  backgroundImageSize: { width: number; height: number };
  /** Current zoom level - 'fit' to fit container, or number for specific zoom (e.g., 1 = 100%, 2 = 200%) */
  zoom?: "fit" | number;
  /** Alt text for accessibility */
  altText?: string;
  /** Additional CSS classes */
  className?: string;
  /** Loading state */
  isLoading?: boolean;
  /** Callback when image loads */
  onImageLoad?: (event: React.SyntheticEvent<HTMLImageElement>) => void;
  /** Callback when zoom changes */
  onZoomChange?: (zoom: "fit" | number) => void;
  /** Table figure polygons to display */
  tableFigureShapes?: DrawingFigureExpandResponseType[];
  /** Drawing-equipment relation points to display as polygons */
  equipmentShapes?: DrawingEquipmentExpandResponseType[];
  /** Drawing-room relation points to display as polygons */
  roomShapes?: DrawingRoomExpandResponseType[];
  /** IDs of shapes to highlight with animation */
  highlightIds?: string[];
  /** Show/hide table figure polygons */
  showTableFigures?: boolean;
  /** Show/hide equipment polygons */
  showEquipments?: boolean;
  /** Show/hide room polygons */
  showRooms?: boolean;
  /** Callback when table figure visibility changes */
  onShowTableFiguresChange?: (show: boolean) => void;
  /** Callback when equipment visibility changes */
  onShowEquipmentsChange?: (show: boolean) => void;
  /** Callback when room visibility changes */
  onShowRoomsChange?: (show: boolean) => void;
  /** Callback when table figure polygon is clicked */
  onTableFigureClick?: (figure: DrawingFigureExpandResponseType) => void;
  /** Callback when equipment polygon is clicked */
  onEquipmentClick?: (equipment: DrawingEquipmentExpandResponseType) => void;
  /** Callback when room polygon is clicked */
  onRoomClick?: (room: DrawingRoomExpandResponseType) => void;
  /** Callback when polygon edit is requested */
  onEditPolygon?: (
    relationId: string,
    type: "table-figure" | "equipment" | "room",
    newPoints: number[],
  ) => Promise<void>;
  /** Callback when polygon delete is requested */
  onDeletePolygon?: (
    relationId: string,
    type: "figure" | "equipment" | "room",
  ) => Promise<void>;
}

export const Canvas: React.FC<CanvasProps> = ({
  backgroundImage,
  backgroundImageSize,
  zoom = "fit",
  altText: _altText = "Canvas",
  className = "",
  isLoading = false,
  onImageLoad,
  onZoomChange,
  tableFigureShapes = [],
  equipmentShapes = [],
  roomShapes = [],
  highlightIds = [],
  showTableFigures = true,
  showEquipments = true,
  showRooms = true,
  onShowTableFiguresChange,
  onShowEquipmentsChange,
  onShowRoomsChange,
  onTableFigureClick,
  onEquipmentClick,
  onRoomClick,
  onEditPolygon,
  onDeletePolygon,
}) => {
  const LEGEND_WIDTH = 200;
  const LEGEND_HEIGHT = 170;
  const { t: tCommon } = useTranslation("common");

  const containerRef = useRef<HTMLDivElement>(null);
  const previewWrapperRef = useRef<HTMLDivElement>(null);
  const [containerSize, setContainerSize] = useState({
    width: 800,
    height: 600,
  });

  // Stage position state for zoom centering
  const [scrollPosition, setScrollPosition] = useState({ x: 0, y: 0 });
  const [viewSize, setViewSize] = useState({ width: 0, height: 0 });

  // Calculate the optimal scale to fit the image in the available container space
  const calculateFitScale = () => {
    if (
      !containerSize.width ||
      !containerSize.height ||
      !backgroundImageSize.width ||
      !backgroundImageSize.height
    ) {
      return 1;
    }

    const widthRatio = containerSize.width / backgroundImageSize.width;
    const heightRatio = containerSize.height / backgroundImageSize.height;

    // Use the smaller ratio to ensure the image fits completely within the container
    return Math.min(widthRatio, heightRatio);
  };

  // Get the current zoom level, calculating fit scale when in fit mode
  const zoomLevel = zoom === "fit" ? calculateFitScale() : zoom;

  // Legend dragging state
  const [legendPosition, setLegendPosition] = useState({ x: 500, y: 200 });
  const [isLegendDragging, setIsLegendDragging] = useState(false);
  const [legendDragStart, setLegendDragStart] = useState({ x: 0, y: 0 });
  // Highlight animation state
  const [isHighlighting, setIsHighlighting] = useState(false);
  // Track if any polygon is in edit mode to prevent navigation
  const [isAnyPolygonEditing, setIsAnyPolygonEditing] = useState(false);
  const editingPolygonIdsRef = useRef<Set<string>>(new Set());

  const clampToWrapper = (x: number, y: number, rect: DOMRect | null) => {
    if (!rect) {
      return { x, y };
    }

    const maxX = Math.max(0, rect.width - LEGEND_WIDTH);
    const maxY = Math.max(0, rect.height - LEGEND_HEIGHT);

    return {
      x: Math.min(Math.max(0, x), maxX),
      y: Math.min(Math.max(0, y), maxY),
    };
  };

  const getWrapperRect = () =>
    previewWrapperRef.current?.getBoundingClientRect() ?? null;

  // Callback to track when a polygon enters/exits edit mode
  const handlePolygonEditModeChange = useCallback(
    (polygonId: string, isEditing: boolean) => {
      if (isEditing) {
        editingPolygonIdsRef.current.add(polygonId);
      } else {
        editingPolygonIdsRef.current.delete(polygonId);
      }
      setIsAnyPolygonEditing(editingPolygonIdsRef.current.size > 0);
    },
    [],
  );

  // Handle double click to toggle zoom
  const handleStageDoubleClick = (e: any) => {
    // Don't zoom if any polygon is in edit mode
    if (isAnyPolygonEditing) {
      return;
    }

    const stage = e.target.getStage();
    const pointerPosition = stage.getPointerPosition();

    if (!pointerPosition) {
      return;
    }

    if (zoom === "fit") {
      // Zooming in: center the clicked point at 2x zoom
      const newZoom = 2;
      const currentScale = calculateFitScale();

      // Calculate the position in the original image coordinates
      // Account for the current fit scale and centering offset
      const imageX =
        (viewSize.width - backgroundImageSize.width * currentScale) / 2;
      const imageY =
        (viewSize.height - backgroundImageSize.height * currentScale) / 2;

      // Convert pointer position to image coordinates
      const imagePointerX = (pointerPosition.x - imageX) / currentScale;
      const imagePointerY = (pointerPosition.y - imageY) / currentScale;

      const newScrollX = imagePointerX * newZoom - containerSize.width / 2;
      const newScrollY = imagePointerY * newZoom - containerSize.height / 2;

      setScrollPosition({ x: newScrollX, y: newScrollY });
      onZoomChange?.(newZoom);
    } else {
      // Zooming out: reset to fit mode and center position
      setScrollPosition({ x: 0, y: 0 });
      onZoomChange?.("fit");
    }
  };

  // Legend drag handlers
  const handleLegendMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsLegendDragging(true);
    setLegendDragStart({
      x: e.clientX - legendPosition.x,
      y: e.clientY - legendPosition.y,
    });
  };

  const handleLegendMouseMove = (e: React.MouseEvent) => {
    if (!isLegendDragging) return;

    e.preventDefault();
    const newX = e.clientX - legendDragStart.x;
    const newY = e.clientY - legendDragStart.y;

    const constrained = clampToWrapper(newX, newY, getWrapperRect());

    setLegendPosition(constrained);
  };

  const handleLegendMouseUp = () => {
    setIsLegendDragging(false);
  };

  // Reset stage position when zoom changes to fit mode externally
  useEffect(() => {
    if (zoom === "fit") {
      // In fit mode, use container size to avoid scrollbars
      setViewSize({
        width: containerSize.width,
        height: containerSize.height,
      });
      setScrollPosition({ x: 0, y: 0 });
    } else {
      // In zoom mode, use scaled image size
      setViewSize({
        width: backgroundImageSize.width * zoomLevel,
        height: backgroundImageSize.height * zoomLevel,
      });
    }
  }, [zoomLevel, containerSize, backgroundImageSize, zoom]);

  // Scroll container to scrollPosition when zoomed in
  useEffect(() => {
    if (zoom !== "fit" && containerRef.current) {
      containerRef.current.scrollLeft = scrollPosition.x;
      containerRef.current.scrollTop = scrollPosition.y;
    }
  }, [scrollPosition, zoom]);

  // Trigger highlighting when highlightIds change
  useEffect(() => {
    if (highlightIds && highlightIds.length > 0) {
      setIsHighlighting(true);
      // Auto-stop after animation completes
      const timer = setTimeout(() => {
        setIsHighlighting(false);
      }, 10000);

      return () => clearTimeout(timer);
    }
  }, [highlightIds]);

  // Update container size
  useEffect(() => {
    const updateSize = () => {
      // Measure the wrapper, not the inner container, to get the fixed viewport size
      if (previewWrapperRef.current) {
        const rect = previewWrapperRef.current.getBoundingClientRect();

        // Get actual container dimensions
        const width = rect.width;
        const height = rect.height;

        // Only update if we have valid dimensions
        if (width > 0 && height > 0) {
          setContainerSize({ width, height });
        }
      }
    };

    // Use ResizeObserver for better tracking of container size changes
    if (previewWrapperRef.current) {
      const resizeObserver = new ResizeObserver(updateSize);

      resizeObserver.observe(previewWrapperRef.current);

      // Initial size calculation - use a small delay to ensure DOM is ready
      const timeoutId = setTimeout(() => {
        updateSize();
      }, 0);

      window.addEventListener("resize", updateSize);

      return () => {
        clearTimeout(timeoutId);
        resizeObserver.disconnect();
        window.removeEventListener("resize", updateSize);
      };
    }
  }, []);

  // Add global mouse event listeners for legend dragging
  useEffect(() => {
    if (isLegendDragging) {
      const handleGlobalMouseMove = (e: MouseEvent) => {
        const newX = e.clientX - legendDragStart.x;
        const newY = e.clientY - legendDragStart.y;

        const constrained = clampToWrapper(newX, newY, getWrapperRect());

        setLegendPosition(constrained);
      };

      const handleGlobalMouseUp = () => {
        setIsLegendDragging(false);
      };

      document.addEventListener("mousemove", handleGlobalMouseMove);
      document.addEventListener("mouseup", handleGlobalMouseUp);

      return () => {
        document.removeEventListener("mousemove", handleGlobalMouseMove);
        document.removeEventListener("mouseup", handleGlobalMouseUp);
      };
    }
  }, [isLegendDragging, legendDragStart, containerSize]);

  useEffect(() => {
    if (containerRef.current) {
      console.log("scrollPosition", scrollPosition);
      setTimeout(() => {
        containerRef.current?.scrollTo({
          left: scrollPosition.x,
          top: scrollPosition.y,
        });
      }, 100);
    }
  }, [scrollPosition, containerRef.current]);

  return (
    <PreviewContainer
      className={className}
      zoom={zoomLevel}
      zoomMode={zoom === "fit" ? "fit" : "zoom"}
    >
      {isLoading ? (
        <div
          className="flex justify-center items-center bg-gray-100 rounded-lg"
          style={{ minHeight: "400px" }}
        >
          <div className="flex flex-col items-center p-3">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500">{tCommon("loading")}...</div>
          </div>
        </div>
      ) : (
        <div
          ref={previewWrapperRef}
          className="relative h-full w-full"
          style={{
            width: "100%",
            overflow: "hidden",
          }}
        >
          <div
            ref={containerRef}
            className="relative bg-background-secondary"
            id="canvas-container"
            style={{
              width:
                containerSize.width > 0 ? `${containerSize.width}px` : "100%",
              height:
                containerSize.height > 0 ? `${containerSize.height}px` : "100%",
              minHeight:
                containerSize.height > 0 ? `${containerSize.height}px` : "100%",
              maxHeight:
                containerSize.height > 0 ? `${containerSize.height}px` : "100%",
              overflow: zoom === "fit" ? "hidden" : "auto",
            }}
          >
            <Stage
              draggable={false}
              height={viewSize.height}
              width={viewSize.width}
              onDblClick={handleStageDoubleClick}
            >
              <Layer>
                <URLImage
                  height={backgroundImageSize.height * zoomLevel}
                  src={backgroundImage}
                  width={backgroundImageSize.width * zoomLevel}
                  x={
                    zoom === "fit"
                      ? (viewSize.width -
                          backgroundImageSize.width * zoomLevel) /
                        2
                      : 0
                  }
                  y={
                    zoom === "fit"
                      ? (viewSize.height -
                          backgroundImageSize.height * zoomLevel) /
                        2
                      : 0
                  }
                  onLoad={() => {
                    // Create a synthetic event for compatibility
                    if (onImageLoad) {
                      const mockImageElement = {
                        naturalWidth: backgroundImageSize.width,
                        naturalHeight: backgroundImageSize.height,
                      } as HTMLImageElement;

                      const syntheticEvent = {
                        currentTarget: mockImageElement,
                        target: mockImageElement,
                        nativeEvent: new Event("load"),
                        bubbles: false,
                        cancelable: false,
                        defaultPrevented: false,
                        eventPhase: 0,
                        isTrusted: true,
                        preventDefault: () => {},
                        isDefaultPrevented: () => false,
                        stopPropagation: () => {},
                        isPropagationStopped: () => false,
                        persist: () => {},
                        timeStamp: Date.now(),
                        type: "load",
                      } as React.SyntheticEvent<HTMLImageElement>;

                      onImageLoad(syntheticEvent);
                    }
                  }}
                />

                {/* Table Figure Polygons */}
                {showTableFigures &&
                  tableFigureShapes.map((tableFigure) => {
                    // pointsPt is an array like [x1, y1, x2, y2, x3, y3, ...]
                    const points = tableFigure.pointsPt;

                    if (!points || points.length < 6) {
                      // Need at least 3 points (6 numbers) to form a polygon
                      return null;
                    }

                    // Ensure all points are numbers and convert to flat array
                    const validPoints = points.filter(
                      (p): p is number => typeof p === "number",
                    );

                    if (validPoints.length < 6) {
                      return null;
                    }

                    // Scale and offset points based on zoom mode
                    const imageOffsetX =
                      zoom === "fit"
                        ? (viewSize.width -
                            backgroundImageSize.width * zoomLevel) /
                          2
                        : 0;
                    const imageOffsetY =
                      zoom === "fit"
                        ? (viewSize.height -
                            backgroundImageSize.height * zoomLevel) /
                          2
                        : 0;

                    const scaledPoints = validPoints.map((p, index) => {
                      const scaled = p * zoomLevel;

                      // Apply offset for centering in fit mode
                      return index % 2 === 0
                        ? scaled + imageOffsetX
                        : scaled + imageOffsetY;
                    });

                    const originalFill = "rgba(59, 130, 246, 0.3)";
                    const originalStroke = "#3b82f6";
                    const handleTableFigureClick = (e: any) => {
                      e.cancelBubble = true; // prevent click from propagating to Stage
                      // Don't navigate if any polygon is in edit mode
                      if (isAnyPolygonEditing) {
                        return;
                      }
                      onTableFigureClick?.(tableFigure);
                    };

                    const handleTableFigureMouseEnter = (e: any) => {
                      const stage = e.target.getStage();

                      if (stage) {
                        stage.container().style.cursor = "pointer";
                      }
                    };

                    const handleTableFigureMouseLeave = (e: any) => {
                      const stage = e.target.getStage();

                      if (stage) {
                        stage.container().style.cursor = "default";
                      }
                    };

                    // Convert scaled points back to original coordinates
                    const handleEditFigure = async (
                      relationId: string,
                      scaledEditedPoints: number[],
                    ) => {
                      // Reverse the scaling and offset transformation
                      const originalPoints = scaledEditedPoints.map(
                        (p, index) => {
                          // Remove offset first
                          const withoutOffset =
                            index % 2 === 0
                              ? p - imageOffsetX
                              : p - imageOffsetY;

                          // Then reverse the zoom scaling
                          return withoutOffset / zoomLevel;
                        },
                      );

                      await onEditPolygon?.(
                        relationId,
                        "table-figure",
                        originalPoints,
                      );
                    };

                    return (
                      <CanvasPolygonRenderer
                        key={tableFigure.id}
                        containerRef={containerRef}
                        fillColor={originalFill}
                        highlightIds={highlightIds}
                        id={tableFigure.id}
                        isAnyPolygonEditing={isAnyPolygonEditing}
                        isHighlighted={
                          isHighlighting &&
                          highlightIds.includes(String(tableFigure.id))
                        }
                        points={scaledPoints}
                        relationId={tableFigure.id}
                        strokeColor={originalStroke}
                        type="figure"
                        onClick={handleTableFigureClick}
                        onDelete={onDeletePolygon}
                        onEdit={handleEditFigure}
                        onEditModeChange={(isEditing) =>
                          handlePolygonEditModeChange(tableFigure.id, isEditing)
                        }
                        onMouseEnter={handleTableFigureMouseEnter}
                        onMouseLeave={handleTableFigureMouseLeave}
                      />
                    );
                  })}

                {/* Render equipment shapes as polygons */}
                {showEquipments &&
                  equipmentShapes.map((equipment) => {
                    // pointsPt is an array like [x1, y1, x2, y2, x3, y3, ...]
                    const points = equipment.pointsPt;

                    if (!points || points.length < 6) {
                      // Need at least 3 points (6 numbers) to form a polygon
                      return null;
                    }

                    // Ensure all points are numbers and convert to flat array
                    const validPoints = points.filter(
                      (p): p is number => typeof p === "number",
                    );

                    if (validPoints.length < 6) {
                      return null;
                    }

                    // Scale and offset points based on zoom mode
                    const imageOffsetX =
                      zoom === "fit"
                        ? (viewSize.width -
                            backgroundImageSize.width * zoomLevel) /
                          2
                        : 0;
                    const imageOffsetY =
                      zoom === "fit"
                        ? (viewSize.height -
                            backgroundImageSize.height * zoomLevel) /
                          2
                        : 0;

                    const scaledPoints = validPoints.map((p, index) => {
                      const scaled = p * zoomLevel;

                      // Apply offset for centering in fit mode
                      return index % 2 === 0
                        ? scaled + imageOffsetX
                        : scaled + imageOffsetY;
                    });

                    const originalFill = "lightblue";
                    const originalStroke = "blue";
                    const handleEquipmentClick = (e: any) => {
                      e.cancelBubble = true; // prevent click from propagating to Stage
                      // Don't navigate if any polygon is in edit mode
                      if (isAnyPolygonEditing) {
                        return;
                      }
                      onEquipmentClick?.(equipment);
                    };

                    const handleEquipmentMouseEnter = (e: any) => {
                      const stage = e.target.getStage();

                      if (stage) {
                        stage.container().style.cursor = "pointer";
                      }
                    };

                    const handleEquipmentMouseLeave = (e: any) => {
                      const stage = e.target.getStage();

                      if (stage) {
                        stage.container().style.cursor = "default";
                      }
                    };

                    // Convert scaled points back to original coordinates
                    const handleEditEquipment = async (
                      relationId: string,
                      scaledEditedPoints: number[],
                    ) => {
                      // Reverse the scaling and offset transformation
                      const originalPoints = scaledEditedPoints.map(
                        (p, index) => {
                          // Remove offset first
                          const withoutOffset =
                            index % 2 === 0
                              ? p - imageOffsetX
                              : p - imageOffsetY;

                          // Then reverse the zoom scaling
                          return withoutOffset / zoomLevel;
                        },
                      );

                      await onEditPolygon?.(
                        relationId,
                        "equipment",
                        originalPoints,
                      );
                    };

                    return (
                      <CanvasPolygonRenderer
                        key={equipment.id || "unknown"}
                        containerRef={containerRef}
                        fillColor={originalFill}
                        highlightIds={highlightIds}
                        id={equipment.id}
                        isAnyPolygonEditing={isAnyPolygonEditing}
                        isHighlighted={
                          isHighlighting &&
                          highlightIds.includes(String(equipment.id))
                        }
                        points={scaledPoints}
                        relationId={equipment.id}
                        strokeColor={originalStroke}
                        type="equipment"
                        onClick={handleEquipmentClick}
                        onDelete={onDeletePolygon}
                        onEdit={handleEditEquipment}
                        onEditModeChange={(isEditing) =>
                          handlePolygonEditModeChange(
                            equipment.id || "unknown",
                            isEditing,
                          )
                        }
                        onMouseEnter={handleEquipmentMouseEnter}
                        onMouseLeave={handleEquipmentMouseLeave}
                      />
                    );
                  })}

                {/* Room Polygons */}
                {showRooms &&
                  roomShapes &&
                  roomShapes.map((room) => {
                    const points = room.pointsPt;

                    if (!points || points.length < 6) {
                      return null;
                    }

                    // Ensure all points are numbers
                    const validPoints = points.filter(
                      (p): p is number => typeof p === "number",
                    );

                    if (validPoints.length < 6) {
                      return null;
                    }

                    // Scale and offset points based on zoom mode
                    const imageOffsetX =
                      zoom === "fit"
                        ? (viewSize.width -
                            backgroundImageSize.width * zoomLevel) /
                          2
                        : 0;
                    const imageOffsetY =
                      zoom === "fit"
                        ? (viewSize.height -
                            backgroundImageSize.height * zoomLevel) /
                          2
                        : 0;

                    const scaledPoints = validPoints.map((p, index) => {
                      const scaled = p * zoomLevel;

                      // Apply offset for centering in fit mode
                      return index % 2 === 0
                        ? scaled + imageOffsetX
                        : scaled + imageOffsetY;
                    });

                    const originalFill = "rgba(139, 92, 246, 0.3)";
                    const originalStroke = "#8b5cf6";

                    const handleRoomClick = (e: any) => {
                      e.cancelBubble = true; // prevent click from propagating to Stage
                      // Don't navigate if any polygon is in edit mode
                      if (isAnyPolygonEditing) {
                        return;
                      }
                      onRoomClick?.(room);
                    };

                    const handleRoomMouseEnter = (e: any) => {
                      const stage = e.target.getStage();

                      if (stage) {
                        stage.container().style.cursor = "pointer";
                      }
                    };

                    const handleRoomMouseLeave = (e: any) => {
                      const stage = e.target.getStage();

                      if (stage) {
                        stage.container().style.cursor = "default";
                      }
                    };

                    // Convert scaled points back to original coordinates
                    const handleEditRoom = async (
                      relationId: string,
                      scaledEditedPoints: number[],
                    ) => {
                      // Reverse the scaling and offset transformation
                      const originalPoints = scaledEditedPoints.map(
                        (p, index) => {
                          // Remove offset first
                          const withoutOffset =
                            index % 2 === 0
                              ? p - imageOffsetX
                              : p - imageOffsetY;

                          // Then reverse the zoom scaling
                          return withoutOffset / zoomLevel;
                        },
                      );

                      await onEditPolygon?.(relationId, "room", originalPoints);
                    };

                    return (
                      <CanvasPolygonRenderer
                        key={room.id}
                        containerRef={containerRef}
                        fillColor={originalFill}
                        highlightIds={highlightIds}
                        id={room.id}
                        isAnyPolygonEditing={isAnyPolygonEditing}
                        isHighlighted={
                          isHighlighting &&
                          highlightIds.includes(String(room.id))
                        }
                        points={scaledPoints}
                        relationId={room.id}
                        strokeColor={originalStroke}
                        type="room"
                        onClick={handleRoomClick}
                        onDelete={onDeletePolygon}
                        onEdit={handleEditRoom}
                        onEditModeChange={(isEditing) =>
                          handlePolygonEditModeChange(room.id, isEditing)
                        }
                        onMouseEnter={handleRoomMouseEnter}
                        onMouseLeave={handleRoomMouseLeave}
                      />
                    );
                  })}
              </Layer>
            </Stage>
          </div>
          {(onShowTableFiguresChange ||
            onShowEquipmentsChange ||
            onShowRoomsChange) && (
            <div
              aria-label={tCommon("legend")}
              className="absolute bg-white rounded-lg shadow-lg border border-gray-200 p-3 z-10 select-none"
              role="region"
              style={{
                left: legendPosition.x,
                top: legendPosition.y,
                width: LEGEND_WIDTH,
                height: LEGEND_HEIGHT,
              }}
            >
              {/* Drag Handle */}
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">
                  {tCommon("legend")}
                </span>
                <button
                  aria-label="Drag to move legend"
                  className="text-gray-400 p-1 rounded hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  style={{
                    cursor: isLegendDragging ? "grabbing" : "grab",
                  }}
                  type="button"
                  onMouseDown={handleLegendMouseDown}
                  onMouseMove={handleLegendMouseMove}
                  onMouseUp={handleLegendMouseUp}
                >
                  <svg
                    fill="currentColor"
                    height="16"
                    viewBox="0 0 16 16"
                    width="16"
                  >
                    <path d="M3 2h2v2H3V2zm4 0h2v2H7V2zm4 0h2v2h-2V2zM3 6h2v2H3V6zm4 0h2v2H7V6zm4 0h2v2h-2V6zM3 10h2v2H3v-2zm4 0h2v2H7v-2zm4 0h2v2h-2v-2z" />
                  </svg>
                </button>
              </div>

              {/* Legend Items */}
              {(onShowTableFiguresChange ||
                onShowEquipmentsChange ||
                onShowRoomsChange) && (
                <div className="space-y-2">
                  {onShowTableFiguresChange && (
                    <label className="flex items-center gap-2 text-sm cursor-pointer">
                      <input
                        checked={showTableFigures}
                        className="w-4 h-4 text-amber-500 border-gray-300 rounded focus:ring-amber-500"
                        type="checkbox"
                        onChange={(e) => {
                          e.stopPropagation();
                          onShowTableFiguresChange(e.target.checked);
                        }}
                      />
                      <span
                        className="flex items-center gap-1 text-white text-sm px-2 py-1 rounded border-2"
                        style={{
                          borderColor: "#3b82f6",
                          backgroundColor: "#3b82f6",
                        }}
                      >
                        <TableIconWhite size={16} />
                        {tCommon("figure")}
                      </span>
                    </label>
                  )}

                  {onShowEquipmentsChange && (
                    <label className="flex items-center gap-2 text-sm cursor-pointer">
                      <input
                        checked={showEquipments}
                        className="w-4 h-4 text-purple-500 border-gray-300 rounded focus:ring-purple-500"
                        type="checkbox"
                        onChange={(e) => {
                          e.stopPropagation();
                          onShowEquipmentsChange(e.target.checked);
                        }}
                      />
                      <span
                        className="flex items-center gap-1 text-white text-sm px-2 py-1 rounded border-2"
                        style={{
                          borderColor: "#8b5cf6",
                          backgroundColor: "#8b5cf6",
                        }}
                      >
                        <EquipmentIconWhite size={16} />
                        {tCommon("equipment")}
                      </span>
                    </label>
                  )}

                  {onShowRoomsChange && (
                    <label className="flex items-center gap-2 text-sm cursor-pointer">
                      <input
                        checked={showRooms}
                        className="w-4 h-4 text-green-500 border-gray-300 rounded focus:ring-green-500"
                        type="checkbox"
                        onChange={(e) => {
                          e.stopPropagation();
                          onShowRoomsChange(e.target.checked);
                        }}
                      />
                      <span
                        className="flex items-center gap-1 text-white text-sm px-2 py-1 rounded border-2"
                        style={{
                          borderColor: "#10b981",
                          backgroundColor: "#10b981",
                        }}
                      >
                        <RoomIconWhite size={16} />
                        {tCommon("room")}
                      </span>
                    </label>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </PreviewContainer>
  );
};

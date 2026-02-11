"use client";

import React, { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { useTranslation } from "react-i18next";

import { PreviewContainer } from "./preview-container";
import { LegendItemConfig } from "./legend-items";
import LoadingIndicator from "./loading-indicator";
import { EditableBBox } from "./editable-bbox";
import { CanvasImage } from "./canvas-image";

interface Bbox {
  topleft: { x: number; y: number };
  bottomright: { x: number; y: number };
}

export interface BoundingBoxItem {
  id: string;
  relationId?: string; // ID of the relation record for editing
  name?: string;
  bbox?: Bbox | null;
  color: string;
  link?: string;
  visible: boolean;
  type?: "figure" | "equipment" | "room" | "floor";
  editable?: boolean;
  isHighlighted?: boolean;
}

interface ImagePreviewProps {
  imageSrc: string;
  backgroundImageSize: { width: number; height: number };
  onImageLoad: (event: React.SyntheticEvent<HTMLImageElement>) => void;
  boundingBoxItems: BoundingBoxItem[];
  legendItems: LegendItemConfig[];
  altText?: string;
  className?: string;
  isLoading?: boolean;
  onBBoxEdit?: (
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
    newBbox: Bbox,
  ) => Promise<void>;
  onBBoxDelete?: (
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
  ) => Promise<void>;
}

export const ImagePreview: React.FC<ImagePreviewProps> = ({
  imageSrc,
  backgroundImageSize,
  onImageLoad,
  boundingBoxItems,
  legendItems,
  altText = "Image preview",
  className = "",
  isLoading = false,
  onBBoxEdit,
  onBBoxDelete,
}) => {
  const { t: tCommon } = useTranslation("common");
  const [zoomMode, setZoomMode] = useState<"fit" | "zoom">("fit"); // Default to fit mode
  const [panOffset, setPanOffset] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const containerRef = useRef<HTMLDivElement>(null);
  const outerContainerRef = useRef<HTMLDivElement>(null);
  const [containerSize, setContainerSize] = useState({ width: 0, height: 0 });

  // Legend dragging state
  const [legendPosition, setLegendPosition] = useState({ x: -1, y: 18 });
  const [isLegendDragging, setIsLegendDragging] = useState(false);
  const [legendDragStart, setLegendDragStart] = useState({ x: 0, y: 0 });

  // Calculate fit ratio based on container and image size
  const calculateFitRatio = () => {
    if (!containerSize.width || !containerSize.height) return 1;

    const widthRatio = containerSize.width / backgroundImageSize.width;
    const heightRatio = containerSize.height / backgroundImageSize.height;

    // Use the smaller ratio to ensure the image fits completely
    return Math.min(widthRatio, heightRatio, 1); // Don't scale up beyond original size
  };

  // Get current zoom ratio
  const getCurrentZoom = () => {
    return zoomMode === "fit" ? calculateFitRatio() : 2; // 200% zoom
  };

  // Update container size on resize and initialize legend position
  useEffect(() => {
    const updateContainerSize = () => {
      if (containerRef.current) {
        const rect = containerRef.current.getBoundingClientRect();

        setContainerSize({ width: rect.width, height: rect.height });
      }
    };

    // Initialize legend position if not already set and we have legend items
    const initializeLegendPosition = () => {
      if (
        legendPosition.x === -1 &&
        legendItems.length > 0 &&
        outerContainerRef.current
      ) {
        setTimeout(() => {
          const container = outerContainerRef.current;

          if (container) {
            const containerRect = container.getBoundingClientRect();

            setLegendPosition({
              x: Math.max(20, containerRect.width - 240), // Position relative to container
              y: 18, // Position relative to container
            });
          }
        }, 100); // Small delay to ensure proper container sizing
      }
    };

    updateContainerSize();
    initializeLegendPosition();
    window.addEventListener("resize", updateContainerSize);

    return () => window.removeEventListener("resize", updateContainerSize);
  }, [imageSrc, legendItems.length, legendPosition.x]);

  // Global mouse event listeners for legend dragging
  useEffect(() => {
    const handleGlobalMouseMove = (e: MouseEvent) => {
      if (isLegendDragging) {
        const container = outerContainerRef.current;

        if (!container) return;

        const containerRect = container.getBoundingClientRect();

        // Calculate new position relative to container
        const newX = e.clientX - containerRect.left - legendDragStart.x;
        const newY = e.clientY - containerRect.top - legendDragStart.y;

        // Constrain to container bounds with some overflow allowed
        const constrainedX = Math.max(
          -150,
          Math.min(containerRect.width + 50, newX),
        );
        const constrainedY = Math.max(
          0,
          Math.min(containerRect.height - 80, newY),
        );

        setLegendPosition({ x: constrainedX, y: constrainedY });
      }
    };

    const handleGlobalMouseUp = () => {
      if (isLegendDragging) {
        setIsLegendDragging(false);
      }
    };

    if (isLegendDragging) {
      document.addEventListener("mousemove", handleGlobalMouseMove);
      document.addEventListener("mouseup", handleGlobalMouseUp);
    }

    return () => {
      document.removeEventListener("mousemove", handleGlobalMouseMove);
      document.removeEventListener("mouseup", handleGlobalMouseUp);
    };
  }, [isLegendDragging, legendDragStart]);

  const handleDoubleClick = (e: React.MouseEvent) => {
    if (zoomMode === "fit") {
      // Calculate the click position relative to the container
      const container = containerRef.current;

      if (container) {
        const containerRect = container.getBoundingClientRect();
        const clickX = e.clientX - containerRect.left;
        const clickY = e.clientY - containerRect.top;

        // Calculate the current zoom ratios
        const fitRatio = calculateFitRatio();
        const zoomRatio = 2; // 200% zoom

        // Calculate the image dimensions in fit mode
        const fitImageWidth = backgroundImageSize.width * fitRatio;
        const fitImageHeight = backgroundImageSize.height * fitRatio;

        // Calculate the center offset of the fit image within the container
        const fitImageOffsetX = (containerSize.width - fitImageWidth) / 2;
        const fitImageOffsetY = (containerSize.height - fitImageHeight) / 2;

        // Calculate the click position relative to the fit image (0,0 at top-left of image)
        const imageClickX = clickX - fitImageOffsetX;
        const imageClickY = clickY - fitImageOffsetY;

        // Only proceed if click is within the image bounds
        if (
          imageClickX >= 0 &&
          imageClickX <= fitImageWidth &&
          imageClickY >= 0 &&
          imageClickY <= fitImageHeight
        ) {
          // Convert click position to normalized coordinates (0-1)
          const normalizedX = imageClickX / fitImageWidth;
          const normalizedY = imageClickY / fitImageHeight;

          // Calculate the zoomed image dimensions
          const zoomedImageWidth = backgroundImageSize.width * zoomRatio;
          const zoomedImageHeight = backgroundImageSize.height * zoomRatio;

          // Calculate the position on the zoomed image that corresponds to the click
          const zoomedClickX = normalizedX * zoomedImageWidth;
          const zoomedClickY = normalizedY * zoomedImageHeight;

          // Calculate the pan offset to center the clicked position in the viewport
          const panX = containerSize.width / 2 - zoomedClickX;
          const panY = containerSize.height / 2 - zoomedClickY;

          // Apply constraints to prevent panning beyond image boundaries
          const minPanX = containerSize.width - zoomedImageWidth;
          const maxPanX = 0;
          const minPanY = containerSize.height - zoomedImageHeight;
          const maxPanY = 0;

          const constrainedPanX = Math.max(minPanX, Math.min(maxPanX, panX));
          const constrainedPanY = Math.max(minPanY, Math.min(maxPanY, panY));

          setPanOffset({ x: constrainedPanX, y: constrainedPanY });
        }
      }
      setZoomMode("zoom"); // Zoom to 200%
    } else {
      setZoomMode("fit"); // Back to fit mode
      setPanOffset({ x: 0, y: 0 }); // Reset pan when going back to fit
    }
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    if (zoomMode === "zoom") {
      setIsDragging(true);
      setDragStart({
        x: e.clientX - panOffset.x,
        y: e.clientY - panOffset.y,
      });
      e.preventDefault();
    }
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging && zoomMode === "zoom") {
      setPanOffset({
        x: e.clientX - dragStart.x,
        y: e.clientY - dragStart.y,
      });
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // Legend drag handlers
  const handleLegendMouseDown = (e: React.MouseEvent) => {
    const container = outerContainerRef.current;

    if (!container) return;

    const containerRect = container.getBoundingClientRect();

    setIsLegendDragging(true);
    setLegendDragStart({
      x: e.clientX - containerRect.left - legendPosition.x,
      y: e.clientY - containerRect.top - legendPosition.y,
    });
    e.preventDefault();
    e.stopPropagation();
  };

  const handleLegendMouseMove = (_e: React.MouseEvent) => {
    // Global event listeners handle the dragging when isLegendDragging is true
    // This is kept for compatibility but the actual dragging is handled globally
  };

  const handleLegendMouseUp = () => {
    setIsLegendDragging(false);
  };

  const renderBoundingBox = (item: BoundingBoxItem) => {
    // Show highlighted items even if not visible, otherwise check visibility
    if (!item.bbox || !item.visible) return null;

    const { topleft, bottomright } = item.bbox;

    if (!topleft || !bottomright) return null;

    // If the item is editable and we have edit/delete handlers, use EditableBBox
    if (item.editable && item.relationId && onBBoxEdit && onBBoxDelete) {
      return (
        <EditableBBox
          key={item.id}
          bbox={item.bbox}
          color={item.color}
          containerHeight={backgroundImageSize.height * getCurrentZoom()}
          containerWidth={backgroundImageSize.width * getCurrentZoom()}
          id={item.id}
          isHighlighted={item.isHighlighted}
          link={item.link}
          name={item.name}
          relationId={item.relationId}
          type={item.type || "figure"}
          onDelete={onBBoxDelete}
          onEdit={onBBoxEdit}
        />
      );
    }

    // Create style for positioning
    const style: React.CSSProperties = {
      position: "absolute",
      left: `${topleft.x * 100}%`,
      top: `${topleft.y * 100}%`,
      width: `${(bottomright.x - topleft.x) * 100}%`,
      height: `${(bottomright.y - topleft.y) * 100}%`,
      borderRadius: "0.25rem",
      cursor: item.link ? "pointer" : "default",
      border: `2px solid ${item.color}`,
      backgroundColor: `${item.color}33`,
    };

    const boundingBoxEquipment = (
      <div
        key={item.id}
        className={"bg-background-white"}
        data-bbox-type={item.type}
        data-relation-id={item.relationId}
        style={style}
        title={item.name || item.id}
      />
    );

    return item.link ? (
      <Link key={item.id} href={item.link}>
        {boundingBoxEquipment}
      </Link>
    ) : (
      boundingBoxEquipment
    );
  };

  const currentZoom = getCurrentZoom();

  return (
    <PreviewContainer
      className={className}
      zoom={currentZoom}
      zoomMode={zoomMode}
    >
      {isLoading ? (
        <div
          className="flex justify-center items-center bg-gray-100 rounded-lg"
          style={{ minHeight: "400px" }}
        >
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500">{tCommon("loading")}...</div>
          </div>
        </div>
      ) : (
        <div
          ref={outerContainerRef}
          className="relative"
          role="presentation"
          onMouseLeave={() => {
            handleLegendMouseUp();
          }}
          onMouseMove={handleLegendMouseMove}
          onMouseUp={handleLegendMouseUp}
        >
          <div
            ref={containerRef}
            aria-label={altText}
            className="relative"
            role={zoomMode === "zoom" ? "application" : "img"}
            style={{
              width: "100%",
              height:
                zoomMode === "fit"
                  ? "100%"
                  : `${backgroundImageSize.height * currentZoom}px`,
              minHeight: "400px", // Minimum height for proper fit calculation
              maxHeight: "70vh",
              overflow: zoomMode === "fit" ? "hidden" : "auto",
              display: zoomMode === "fit" ? "flex" : "block",
              justifyContent: zoomMode === "fit" ? "center" : "normal",
              alignItems: zoomMode === "fit" ? "center" : "normal",
              cursor:
                zoomMode === "zoom"
                  ? isDragging
                    ? "grabbing"
                    : "grab"
                  : "default",
            }}
            tabIndex={zoomMode === "zoom" ? 0 : -1}
            onKeyDown={(e) => {
              if (zoomMode === "zoom") {
                const step = 10;

                switch (e.key) {
                  case "ArrowLeft":
                    e.preventDefault();
                    setPanOffset((prev) => ({ ...prev, x: prev.x + step }));
                    break;
                  case "ArrowRight":
                    e.preventDefault();
                    setPanOffset((prev) => ({ ...prev, x: prev.x - step }));
                    break;
                  case "ArrowUp":
                    e.preventDefault();
                    setPanOffset((prev) => ({ ...prev, y: prev.y + step }));
                    break;
                  case "ArrowDown":
                    e.preventDefault();
                    setPanOffset((prev) => ({ ...prev, y: prev.y - step }));
                    break;
                }
              }
            }}
            onMouseDown={zoomMode === "zoom" ? handleMouseDown : undefined}
            onMouseLeave={() => {
              if (zoomMode === "zoom") {
                handleMouseUp();
              }
            }}
            onMouseMove={(e) => {
              if (zoomMode === "zoom") {
                handleMouseMove(e);
              }
            }}
            onMouseUp={() => {
              if (zoomMode === "zoom") {
                handleMouseUp();
              }
            }}
          >
            <div
              className="relative bg-background-white shadow-lg"
              style={{
                width: backgroundImageSize.width * currentZoom,
                height: backgroundImageSize.height * currentZoom,
                maxWidth: zoomMode === "fit" ? "100%" : "none",
                maxHeight: zoomMode === "fit" ? "100%" : "none",
                transform:
                  zoomMode === "zoom"
                    ? `translate(${panOffset.x}px, ${panOffset.y}px)`
                    : "none",
                transition: isDragging ? "none" : "transform 0.2s ease",
                position: zoomMode === "fit" ? "relative" : "absolute",
                top: zoomMode === "fit" ? "auto" : "0",
                left: zoomMode === "fit" ? "auto" : "0",
              }}
              onDoubleClick={handleDoubleClick}
            >
              {/* {imageSrc ? ( */}
              <CanvasImage
                alt={altText}
                className="block"
                height={backgroundImageSize.height}
                src={imageSrc}
                style={{
                  width: backgroundImageSize.width * currentZoom,
                  height: backgroundImageSize.height * currentZoom,
                }}
                width={backgroundImageSize.width}
                onLoad={(e) => {
                  onImageLoad(e);
                  // Set initial legend position only if not already set
                  if (legendPosition.x === -1 && legendItems.length > 0) {
                    setTimeout(() => {
                      const container = outerContainerRef.current;

                      if (container) {
                        const containerRect = container.getBoundingClientRect();

                        setLegendPosition({
                          x: Math.max(20, containerRect.width - 240), // Position relative to container
                          y: 18, // Position relative to container
                        });
                      }
                    }, 100); // Small delay to ensure proper container sizing
                  }
                }}
              />

              {/* Render all bounding boxes sorted by area (largest first, so smallest renders on top) */}
              {[...boundingBoxItems]
                .sort((a, b) => {
                  // Calculate area for each bbox
                  const areaA = a.bbox
                    ? (a.bbox.bottomright.x - a.bbox.topleft.x) *
                      (a.bbox.bottomright.y - a.bbox.topleft.y)
                    : 0;
                  const areaB = b.bbox
                    ? (b.bbox.bottomright.x - b.bbox.topleft.x) *
                      (b.bbox.bottomright.y - b.bbox.topleft.y)
                    : 0;

                  // Sort descending (larger first) so smaller boxes render last (on top)
                  return areaB - areaA;
                })
                .map(renderBoundingBox)}
            </div>
          </div>

          {/* Draggable Legend Overlay - Positioned absolute relative to preview container, moves with page scroll but fixed during preview scroll */}
          {legendItems.length > 0 && legendPosition.x !== -1 && (
            <div
              aria-label={`${tCommon("legend")} - ${tCommon("dragToMove")}`}
              className="absolute bg-background-white border border-border rounded-lg shadow-lg p-3 legend-container"
              role="button"
              style={{
                left: `${legendPosition.x}px`,
                top: `${legendPosition.y}px`,
                cursor: isLegendDragging ? "grabbing" : "grab",
                userSelect: "none",
                zIndex: 10,
              }}
              tabIndex={0}
              onKeyDown={(e) => {
                const step = 10;

                switch (e.key) {
                  case "ArrowLeft":
                    e.preventDefault();
                    setLegendPosition((prev) => ({
                      ...prev,
                      x: Math.max(-150, prev.x - step),
                    }));
                    break;
                  case "ArrowRight":
                    e.preventDefault();
                    setLegendPosition((prev) => ({
                      ...prev,
                      x: prev.x + step,
                    }));
                    break;
                  case "ArrowUp":
                    e.preventDefault();
                    setLegendPosition((prev) => ({
                      ...prev,
                      y: Math.max(0, prev.y - step),
                    }));
                    break;
                  case "ArrowDown":
                    e.preventDefault();
                    setLegendPosition((prev) => ({
                      ...prev,
                      y: prev.y + step,
                    }));
                    break;
                  case "Escape":
                    e.preventDefault();
                    e.currentTarget.blur();
                    break;
                }
              }}
              onMouseDown={handleLegendMouseDown}
            >
              {/* Drag Handle */}
              <div className="flex items-center justify-between mb-2">
                <span className="text-body-s-bold text-text-grey">
                  {tCommon("legend")}
                </span>
                <div className="text-text-grey cursor-grab">
                  <svg
                    fill="currentColor"
                    height="16"
                    viewBox="0 0 16 16"
                    width="16"
                  >
                    <path d="M3 2h2v2H3V2zm4 0h2v2H7V2zm4 0h2v2h-2V2zM3 6h2v2H3V6zm4 0h2v2H7V6zm4 0h2v2h-2V6zM3 10h2v2H3v-2zm4 0h2v2H7v-2zm4 0h2v2h-2v-2z" />
                  </svg>
                </div>
              </div>

              {/* Legend Items */}
              <div className="space-y-2">
                {legendItems.map((item) => (
                  <label
                    key={item.key}
                    className="flex items-center gap-2 text-body-s cursor-pointer"
                  >
                    <input
                      checked={item.checked}
                      className="w-4 h-4 text-main-primary border-border rounded focus:ring-main-primary"
                      type="checkbox"
                      onChange={(e) => {
                        e.stopPropagation();
                        item.onChange(e.target.checked);
                      }}
                    />
                    <span
                      className="flex items-center gap-1 text-background-white text-body-s px-2 py-1 rounded border-2"
                      style={{
                        borderColor: item.color,
                        backgroundColor: item.color,
                      }}
                    >
                      {item.icon}
                      {item.label}
                    </span>
                  </label>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </PreviewContainer>
  );
};

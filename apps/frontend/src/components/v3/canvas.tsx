"use client";

import React, {
  useRef,
  useEffect,
  useState,
  useCallback,
  useMemo,
} from "react";
import { useTranslation } from "react-i18next";

import {
  DrawingEquipmentExpandResponseType,
  DrawingFigureExpandResponseType,
  DrawingRoomExpandResponseType,
} from "@/types/relation-types";

interface CanvasV3Props {
  backgroundImage: string;
  backgroundImageSize: { width: number; height: number };
  zoom?: "fit" | number;
  onZoomChange?: (zoom: "fit" | number) => void;
  tableFigureShapes?: DrawingFigureExpandResponseType[];
  equipmentShapes?: DrawingEquipmentExpandResponseType[];
  roomShapes?: DrawingRoomExpandResponseType[];
  highlightIds?: string[];
  onOpenTableFigure?: (figure: DrawingFigureExpandResponseType) => void;
  onOpenEquipment?: (equipment: DrawingEquipmentExpandResponseType) => void;
  onOpenRoom?: (room: DrawingRoomExpandResponseType) => void;
  onUpdatePolygon?: (
    relationId: string,
    type: "table-figure" | "equipment" | "room",
    newPoints: number[],
  ) => Promise<void>;
  onDeletePolygon?: (
    relationId: string,
    type: "figure" | "equipment" | "room",
  ) => Promise<void>;
  onPolygonSelect?: (relationId: string | null) => void;
}

interface PolygonShape {
  id: string;
  points: number[];
  type: "table-figure" | "equipment" | "room";
  fillColor: string;
  strokeColor: string;
  data: any;
}

interface Point {
  x: number;
  y: number;
}

export const CanvasV3: React.FC<CanvasV3Props> = ({
  backgroundImage,
  backgroundImageSize,
  zoom = "fit",
  onZoomChange,
  tableFigureShapes = [],
  equipmentShapes = [],
  roomShapes = [],
  highlightIds = [],
  onOpenTableFigure,
  onOpenEquipment,
  onOpenRoom,
  onUpdatePolygon,
  onDeletePolygon,
  onPolygonSelect,
}) => {
  const { t } = useTranslation("common");
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const [image, setImage] = useState<HTMLImageElement | null>(null);
  const [containerSize, setContainerSize] = useState({
    width: 800,
    height: 600,
  });
  const [selectedPolygonId, setSelectedPolygonId] = useState<string | null>(
    null,
  );
  const [isEditing, setIsEditing] = useState(false);
  const [editedPoints, setEditedPoints] = useState<number[]>([]);

  // Notify parent when polygon selection changes
  useEffect(() => {
    if (onPolygonSelect) {
      onPolygonSelect(selectedPolygonId);
    }
  }, [selectedPolygonId, onPolygonSelect]);
  const [draggingPointIndex, setDraggingPointIndex] = useState<number | null>(
    null,
  );
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [toolboxPosition, setToolboxPosition] = useState({ x: 0, y: 0 });
  const lastClickTime = useRef<number>(0);
  const [hoverAddPoint, setHoverAddPoint] = useState<{
    x: number;
    y: number;
  } | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  // Animation state for highlighting
  const [animationProgress, setAnimationProgress] = useState(0);
  const animationFrameRef = useRef<number | null>(null);

  // Legend state
  const [showTableFigures, setShowTableFigures] = useState(true);
  const [showEquipments, setShowEquipments] = useState(true);
  const [showRooms, setShowRooms] = useState(true);
  const [legendPosition, setLegendPosition] = useState({ x: 20, y: 20 });
  const [isLegendDragging, setIsLegendDragging] = useState(false);
  const [legendDragStart, setLegendDragStart] = useState({ x: 0, y: 0 });

  // Toolbox dragging state
  const [isToolboxDragging, setIsToolboxDragging] = useState(false);
  const [toolboxDragStart, setToolboxDragStart] = useState({ x: 0, y: 0 });
  const toolboxRef = useRef<HTMLDivElement>(null);

  const LEGEND_WIDTH = 200;
  const LEGEND_HEIGHT = 170;

  // Calculate initial scale to fit background image
  const initialScale = useMemo(() => {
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

    return Math.min(widthRatio, heightRatio);
  }, [containerSize, backgroundImageSize]);

  // Get current scale
  // When zoom is a number, it means "N times the fit scale"
  const scale = zoom === "fit" ? initialScale : initialScale * zoom;

  // Calculate canvas style dimensions
  const canvasStyleWidth = backgroundImageSize.width * scale;
  const canvasStyleHeight = backgroundImageSize.height * scale;

  // Prepare polygon shapes (filtered by visibility)
  const polygonShapes = useMemo<PolygonShape[]>(() => {
    const shapes: PolygonShape[] = [];

    // Table figures
    if (showTableFigures) {
      tableFigureShapes.forEach((figure) => {
        if (figure.pointsPt && figure.pointsPt.length >= 6) {
          const validPoints = figure.pointsPt.filter(
            (p): p is number => typeof p === "number",
          );

          if (validPoints.length >= 6) {
            shapes.push({
              id: figure.id,
              points: validPoints,
              type: "table-figure",
              fillColor: "rgba(59, 130, 246, 0.3)",
              strokeColor: "#3b82f6",
              data: figure,
            });
          }
        }
      });
    }

    // Equipment
    if (showEquipments) {
      equipmentShapes.forEach((equipment) => {
        if (equipment.pointsPt && equipment.pointsPt.length >= 6) {
          const validPoints = equipment.pointsPt.filter(
            (p): p is number => typeof p === "number",
          );

          if (validPoints.length >= 6) {
            shapes.push({
              id: equipment.id || "unknown",
              points: validPoints,
              type: "equipment",
              fillColor: "rgba(139, 92, 246, 0.3)",
              strokeColor: "#8b5cf6",
              data: equipment,
            });
          }
        }
      });
    }

    // Rooms
    if (showRooms) {
      roomShapes.forEach((room) => {
        if (room.pointsPt && room.pointsPt.length >= 6) {
          const validPoints = room.pointsPt.filter(
            (p): p is number => typeof p === "number",
          );

          if (validPoints.length >= 6) {
            shapes.push({
              id: room.id,
              points: validPoints,
              type: "room",
              fillColor: "rgba(16, 185, 129, 0.3)",
              strokeColor: "#10b981",
              data: room,
            });
          }
        }
      });
    }

    return shapes;
  }, [
    tableFigureShapes,
    equipmentShapes,
    roomShapes,
    showTableFigures,
    showEquipments,
    showRooms,
  ]);

  // Load background image
  useEffect(() => {
    const img = new Image();

    img.crossOrigin = "anonymous";
    img.src = backgroundImage;
    img.onload = () => {
      setImage(img);
    };
  }, [backgroundImage]);

  // Update container size
  useEffect(() => {
    const updateSize = () => {
      if (containerRef.current) {
        const rect = containerRef.current.getBoundingClientRect();

        if (rect.width > 0 && rect.height > 0) {
          setContainerSize({ width: rect.width, height: rect.height });
        }
      }
    };

    const resizeObserver = new ResizeObserver(updateSize);

    if (containerRef.current) {
      resizeObserver.observe(containerRef.current);
    }

    updateSize();

    return () => {
      resizeObserver.disconnect();
    };
  }, []);

  // Animation loop for highlighting
  useEffect(() => {
    if (highlightIds && highlightIds.length > 0) {
      let startTime = Date.now();

      const animate = () => {
        const elapsed = Date.now() - startTime;
        const progress = (elapsed % 2000) / 2000; // 2 second cycle

        setAnimationProgress(progress);

        animationFrameRef.current = requestAnimationFrame(animate);
      };

      animationFrameRef.current = requestAnimationFrame(animate);

      return () => {
        if (animationFrameRef.current) {
          cancelAnimationFrame(animationFrameRef.current);
        }
      };
    } else {
      setAnimationProgress(0);
    }
  }, [highlightIds]);

  // Center view on highlighted polygon when zoomed in
  useEffect(() => {
    // Only center if we have highlighted IDs and canvas is zoomed in
    if (
      highlightIds &&
      highlightIds.length > 0 &&
      zoom !== "fit" &&
      scrollContainerRef.current &&
      polygonShapes.length > 0
    ) {
      // Find the first highlighted polygon
      const highlightedShape = polygonShapes.find((shape) =>
        highlightIds.includes(shape.id),
      );

      if (highlightedShape) {
        // Calculate the center of the polygon
        const points = highlightedShape.points;
        let sumX = 0;
        let sumY = 0;
        const numPoints = points.length / 2;

        for (let i = 0; i < points.length; i += 2) {
          sumX += points[i];
          sumY += points[i + 1];
        }

        const centerX = sumX / numPoints;
        const centerY = sumY / numPoints;

        // Convert polygon center to screen coordinates
        const screenCenterX = centerX * scale;
        const screenCenterY = centerY * scale;

        // Calculate scroll position to center the polygon
        const scrollX = screenCenterX - containerSize.width / 2;
        const scrollY = screenCenterY - containerSize.height / 2;

        // Scroll to center the highlighted polygon
        requestAnimationFrame(() => {
          if (scrollContainerRef.current) {
            scrollContainerRef.current.scrollTo({
              left: Math.max(0, scrollX),
              top: Math.max(0, scrollY),
              behavior: "smooth",
            });
          }
        });
      }
    }
  }, [highlightIds, zoom, scale, containerSize, polygonShapes]);

  // Point in polygon test
  const isPointInPolygon = useCallback(
    (point: Point, polygon: number[]): boolean => {
      let inside = false;
      const x = point.x;
      const y = point.y;

      for (let i = 0, j = polygon.length - 2; i < polygon.length; i += 2) {
        const xi = polygon[i];
        const yi = polygon[i + 1];
        const xj = polygon[j];
        const yj = polygon[j + 1];

        const intersect =
          yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi;

        if (intersect) inside = !inside;

        j = i;
      }

      return inside;
    },
    [],
  );

  // Draw canvas
  const drawCanvas = useCallback(() => {
    const canvas = canvasRef.current;

    if (!canvas || !image) return;

    const ctx = canvas.getContext("2d");

    if (!ctx) return;

    // Set canvas actual size to background image size
    canvas.width = backgroundImageSize.width;
    canvas.height = backgroundImageSize.height;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw background image
    ctx.drawImage(
      image,
      0,
      0,
      backgroundImageSize.width,
      backgroundImageSize.height,
    );

    // Draw polygons
    polygonShapes.forEach((shape) => {
      const isSelected = selectedPolygonId === shape.id;
      const isHighlighted = highlightIds.includes(shape.id);

      // Skip non-selected polygons when a polygon is selected
      if (selectedPolygonId && !isSelected) {
        return;
      }

      ctx.save();

      // Draw polygon
      ctx.beginPath();
      const points = isEditing && isSelected ? editedPoints : shape.points;

      for (let i = 0; i < points.length; i += 2) {
        const x = points[i];
        const y = points[i + 1];

        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      }
      ctx.closePath();

      // Apply animation effects for highlighted polygons
      if (isHighlighted && animationProgress > 0) {
        // Create pulsing effect using sine wave (0 to 1 to 0)
        const pulse = Math.sin(animationProgress * Math.PI * 2) * 0.5 + 0.5;

        // Glow effect with shadow
        ctx.shadowColor = "rgba(255, 215, 0, " + pulse + ")";
        ctx.shadowBlur = 20 + pulse * 30;

        // Fill with animated opacity
        const fillOpacity = 0.4 + pulse * 0.3;

        ctx.fillStyle = `rgba(255, 215, 0, ${fillOpacity})`;
        ctx.fill();

        // Stroke with animated width and color
        ctx.strokeStyle = `rgba(255, 200, 0, ${0.8 + pulse * 0.2})`;
        ctx.lineWidth = 3 + pulse * 2;
        ctx.stroke();

        // Reset shadow
        ctx.shadowColor = "transparent";
        ctx.shadowBlur = 0;
      } else {
        // Normal rendering
        ctx.fillStyle = isSelected
          ? shape.fillColor.replace("0.3", "0.5")
          : shape.fillColor;
        ctx.fill();

        ctx.strokeStyle = isSelected ? "#000" : shape.strokeColor;
        ctx.lineWidth = isSelected ? 3 : 2;
        ctx.stroke();
      }

      // Draw control points when editing
      if (isEditing && isSelected) {
        for (let i = 0; i < points.length; i += 2) {
          const x = points[i];
          const y = points[i + 1];

          ctx.beginPath();
          ctx.arc(x, y, 5, 0, Math.PI * 2);
          ctx.fillStyle = "#fff";
          ctx.fill();
          ctx.strokeStyle = "#000";
          ctx.lineWidth = 2;
          ctx.stroke();
        }

        // Draw hover point indicator (for adding new points)
        if (hoverAddPoint) {
          ctx.beginPath();
          ctx.arc(hoverAddPoint.x, hoverAddPoint.y, 4, 0, Math.PI * 2);
          ctx.fillStyle = "#4ade80";
          ctx.fill();
          ctx.strokeStyle = "#22c55e";
          ctx.lineWidth = 2;
          ctx.stroke();
        }
      }

      ctx.restore();
    });
  }, [
    image,
    backgroundImageSize,
    polygonShapes,
    selectedPolygonId,
    highlightIds,
    isEditing,
    editedPoints,
    hoverAddPoint,
    animationProgress,
  ]);

  // Redraw when dependencies change
  useEffect(() => {
    drawCanvas();
  }, [drawCanvas]);

  // Get mouse position relative to canvas
  const getCanvasMousePosition = useCallback(
    (e: React.MouseEvent<HTMLCanvasElement>): Point => {
      const canvas = canvasRef.current;

      if (!canvas) return { x: 0, y: 0 };

      const rect = canvas.getBoundingClientRect();
      const scaleX = backgroundImageSize.width / rect.width;
      const scaleY = backgroundImageSize.height / rect.height;

      return {
        x: (e.clientX - rect.left) * scaleX,
        y: (e.clientY - rect.top) * scaleY,
      };
    },
    [backgroundImageSize],
  );

  // Helper function to check if point is near a line segment
  const isPointNearLineSegment = useCallback(
    (point: Point, p1: Point, p2: Point, threshold: number = 8): boolean => {
      const lineLength = Math.sqrt((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2);

      if (lineLength === 0) return false;

      const t = Math.max(
        0,
        Math.min(
          1,
          ((point.x - p1.x) * (p2.x - p1.x) +
            (point.y - p1.y) * (p2.y - p1.y)) /
            (lineLength * lineLength),
        ),
      );

      const projectionX = p1.x + t * (p2.x - p1.x);
      const projectionY = p1.y + t * (p2.y - p1.y);

      const distance = Math.sqrt(
        (point.x - projectionX) ** 2 + (point.y - projectionY) ** 2,
      );

      return distance <= threshold;
    },
    [],
  );

  // Handle canvas click
  const handleCanvasClick = useCallback(
    (e: React.MouseEvent<HTMLCanvasElement>) => {
      const now = Date.now();
      const timeSinceLastClick = now - lastClickTime.current;

      lastClickTime.current = now;

      // Double click detection (within 300ms)
      if (timeSinceLastClick < 300) {
        // Double click - toggle zoom
        if (onZoomChange) {
          if (zoom === "fit") {
            // Zoom in and center on clicked point
            const point = getCanvasMousePosition(e);
            const newZoom = 2;

            onZoomChange(newZoom);

            // Wait for next frame to scroll to center the clicked point
            requestAnimationFrame(() => {
              if (scrollContainerRef.current) {
                const scrollContainer = scrollContainerRef.current;
                // Calculate the new scale (initialScale * zoom)
                const newScale = initialScale * newZoom;
                const scrollX = point.x * newScale - containerSize.width / 2;
                const scrollY = point.y * newScale - containerSize.height / 2;

                scrollContainer.scrollTo({
                  left: Math.max(0, scrollX),
                  top: Math.max(0, scrollY),
                  behavior: "smooth",
                });
              }
            });
          } else {
            onZoomChange("fit");
          }
        }

        return;
      }

      // Single click
      const point = getCanvasMousePosition(e);

      // If in editing mode, check if clicked on a line segment to add a point
      if (isEditing && selectedPolygonId && editedPoints.length >= 6) {
        // First check if clicking on an existing point (to avoid conflict)
        let clickedOnPoint = false;

        for (let i = 0; i < editedPoints.length; i += 2) {
          const px = editedPoints[i];
          const py = editedPoints[i + 1];
          const distance = Math.sqrt((point.x - px) ** 2 + (point.y - py) ** 2);

          if (distance < 10) {
            clickedOnPoint = true;
            break;
          }
        }

        // Only add point if not clicking on existing point
        if (!clickedOnPoint) {
          // Check if clicked near any line segment
          for (let i = 0; i < editedPoints.length; i += 2) {
            const nextIndex = (i + 2) % editedPoints.length;
            const p1 = { x: editedPoints[i], y: editedPoints[i + 1] };
            const p2 = {
              x: editedPoints[nextIndex],
              y: editedPoints[nextIndex + 1],
            };

            if (isPointNearLineSegment(point, p1, p2)) {
              // Add new point between these two points
              const newPoints = [...editedPoints];

              newPoints.splice(i + 2, 0, point.x, point.y);
              setEditedPoints(newPoints);

              return;
            }
          }
        }

        return;
      }

      if (isEditing) return; // Ignore other clicks while editing

      // Check if clicked on any polygon
      let clickedShape: PolygonShape | null = null;

      for (let i = polygonShapes.length - 1; i >= 0; i--) {
        const shape = polygonShapes[i];

        if (isPointInPolygon(point, shape.points)) {
          clickedShape = shape;
          break;
        }
      }

      if (clickedShape) {
        // Select polygon
        setSelectedPolygonId(clickedShape.id);
        setIsEditing(false);
        setShowDeleteConfirm(false);

        // Calculate toolbox position (relative to container, like legend)
        setToolboxPosition({
          x: 20,
          y: 200, // Position below legend
        });
      } else {
        // Clicked on empty space - deselect
        setSelectedPolygonId(null);
        setIsEditing(false);
        setShowDeleteConfirm(false);
      }
    },
    [
      zoom,
      onZoomChange,
      isEditing,
      getCanvasMousePosition,
      polygonShapes,
      isPointInPolygon,
      containerSize,
      selectedPolygonId,
      editedPoints,
      isPointNearLineSegment,
    ],
  );

  // Handle mouse down for dragging control points
  const handleCanvasMouseDown = useCallback(
    (e: React.MouseEvent<HTMLCanvasElement>) => {
      if (!isEditing || !selectedPolygonId) return;

      const point = getCanvasMousePosition(e);

      // Check if clicked on a control point
      for (let i = 0; i < editedPoints.length; i += 2) {
        const px = editedPoints[i];
        const py = editedPoints[i + 1];
        const distance = Math.sqrt((point.x - px) ** 2 + (point.y - py) ** 2);

        if (distance < 10) {
          setDraggingPointIndex(i);
          break;
        }
      }
    },
    [isEditing, selectedPolygonId, editedPoints, getCanvasMousePosition],
  );

  // Handle mouse move for dragging control points
  const handleCanvasMouseMove = useCallback(
    (e: React.MouseEvent<HTMLCanvasElement>) => {
      const point = getCanvasMousePosition(e);

      // If dragging a point, update its position
      if (draggingPointIndex !== null) {
        const newPoints = [...editedPoints];

        newPoints[draggingPointIndex] = point.x;
        newPoints[draggingPointIndex + 1] = point.y;

        setEditedPoints(newPoints);
        setHoverAddPoint(null); // Hide hover indicator while dragging

        return;
      }

      // If in editing mode but not dragging, check if hovering over a line segment
      if (isEditing && selectedPolygonId && editedPoints.length >= 6) {
        // First check if hovering over an existing point
        let hoveringOverPoint = false;

        for (let i = 0; i < editedPoints.length; i += 2) {
          const px = editedPoints[i];
          const py = editedPoints[i + 1];
          const distance = Math.sqrt((point.x - px) ** 2 + (point.y - py) ** 2);

          if (distance < 10) {
            hoveringOverPoint = true;
            break;
          }
        }

        // Only show hover indicator if not hovering over existing point
        if (!hoveringOverPoint) {
          // Check if near any line segment
          for (let i = 0; i < editedPoints.length; i += 2) {
            const nextIndex = (i + 2) % editedPoints.length;
            const p1 = { x: editedPoints[i], y: editedPoints[i + 1] };
            const p2 = {
              x: editedPoints[nextIndex],
              y: editedPoints[nextIndex + 1],
            };

            if (isPointNearLineSegment(point, p1, p2)) {
              // Calculate the closest point on the line segment
              const lineLength = Math.sqrt(
                (p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2,
              );
              const t = Math.max(
                0,
                Math.min(
                  1,
                  ((point.x - p1.x) * (p2.x - p1.x) +
                    (point.y - p1.y) * (p2.y - p1.y)) /
                    (lineLength * lineLength),
                ),
              );
              const projectionX = p1.x + t * (p2.x - p1.x);
              const projectionY = p1.y + t * (p2.y - p1.y);

              setHoverAddPoint({ x: projectionX, y: projectionY });

              return;
            }
          }
        }
      }

      // Not hovering over any line segment
      setHoverAddPoint(null);
    },
    [
      draggingPointIndex,
      editedPoints,
      getCanvasMousePosition,
      isEditing,
      selectedPolygonId,
      isPointNearLineSegment,
    ],
  );

  // Handle mouse up
  const handleCanvasMouseUp = useCallback(() => {
    if (draggingPointIndex !== null && editedPoints.length > 6) {
      // Check if the dragged point is near another point
      const draggedX = editedPoints[draggingPointIndex];
      const draggedY = editedPoints[draggingPointIndex + 1];

      // Check distance to all other points
      for (let i = 0; i < editedPoints.length; i += 2) {
        // Skip the dragged point itself
        if (i === draggingPointIndex) continue;

        const otherX = editedPoints[i];
        const otherY = editedPoints[i + 1];
        const distance = Math.sqrt(
          (draggedX - otherX) ** 2 + (draggedY - otherY) ** 2,
        );

        // If within threshold distance, remove the dragged point
        if (distance < 15) {
          const newPoints = [...editedPoints];

          newPoints.splice(draggingPointIndex, 2);
          setEditedPoints(newPoints);
          setDraggingPointIndex(null);

          return;
        }
      }
    }

    setDraggingPointIndex(null);
  }, [draggingPointIndex, editedPoints]);

  // Handle mouse leave to clear hover state
  const handleCanvasMouseLeave = useCallback(() => {
    setHoverAddPoint(null);
  }, []);

  // Get selected shape
  const selectedShape = useMemo(
    () => polygonShapes.find((s) => s.id === selectedPolygonId),
    [polygonShapes, selectedPolygonId],
  );

  // Handle edit button click
  const handleEditClick = () => {
    if (!selectedShape) return;

    setIsEditing(true);
    setEditedPoints([...selectedShape.points]);
    setShowDeleteConfirm(false);
  };

  // Handle save button click
  const handleSaveClick = async () => {
    if (!selectedShape || !onUpdatePolygon || isSaving) return;

    try {
      setIsSaving(true);
      // Ensure loading indicator is visible for at least 500ms
      await Promise.all([
        onUpdatePolygon(selectedShape.id, selectedShape.type, editedPoints),
        new Promise((resolve) => setTimeout(resolve, 500)),
      ]);
      setIsEditing(false);
      setSelectedPolygonId(null);
    } catch (error) {
      console.error("Failed to save polygon:", error);
      alert("Failed to save polygon. Please try again.");
    } finally {
      setIsSaving(false);
    }
  };

  // Handle cancel button click
  const handleCancelClick = () => {
    setIsEditing(false);
    setEditedPoints([]);
  };

  // Handle delete button click
  const handleDeleteClick = () => {
    setShowDeleteConfirm(true);
  };

  // Handle confirm delete
  const handleConfirmDelete = async () => {
    if (!selectedShape || !onDeletePolygon || isDeleting) return;

    // Map type to match the expected type in onDeletePolygon
    const deleteType =
      selectedShape.type === "table-figure" ? "figure" : selectedShape.type;

    try {
      setIsDeleting(true);
      // Ensure loading indicator is visible for at least 500ms
      await Promise.all([
        onDeletePolygon(selectedShape.id, deleteType),
        new Promise((resolve) => setTimeout(resolve, 500)),
      ]);
      setSelectedPolygonId(null);
      setShowDeleteConfirm(false);
      setIsEditing(false);
    } catch (error) {
      console.error("Failed to delete polygon:", error);
      alert("Failed to delete polygon. Please try again.");
    } finally {
      setIsDeleting(false);
    }
  };

  // Handle cancel delete
  const handleCancelDelete = () => {
    setShowDeleteConfirm(false);
  };

  // Handle open button click
  const handleOpenClick = () => {
    if (!selectedShape) return;

    if (selectedShape.type === "table-figure" && onOpenTableFigure) {
      onOpenTableFigure(selectedShape.data);
    } else if (selectedShape.type === "equipment" && onOpenEquipment) {
      onOpenEquipment(selectedShape.data);
    } else if (selectedShape.type === "room" && onOpenRoom) {
      onOpenRoom(selectedShape.data);
    }
  };

  // Legend drag handlers
  const clampToContainer = (x: number, y: number) => {
    if (!containerRef.current) {
      return { x, y };
    }

    const rect = containerRef.current.getBoundingClientRect();
    const maxX = Math.max(0, rect.width - LEGEND_WIDTH);
    const maxY = Math.max(0, rect.height - LEGEND_HEIGHT);

    return {
      x: Math.min(Math.max(0, x), maxX),
      y: Math.min(Math.max(0, y), maxY),
    };
  };

  // Toolbox drag clamping - uses container bounds like legend panel
  const clampToolboxToContainer = (x: number, y: number) => {
    if (!containerRef.current || !toolboxRef.current) {
      return { x, y };
    }

    const containerRect = containerRef.current.getBoundingClientRect();
    const toolboxRect = toolboxRef.current.getBoundingClientRect();
    const toolboxWidth = toolboxRect.width;
    const toolboxHeight = toolboxRect.height;

    // Clamp to container bounds
    const maxX = Math.max(0, containerRect.width - toolboxWidth);
    const maxY = Math.max(0, containerRect.height - toolboxHeight);

    return {
      x: Math.min(Math.max(0, x), maxX),
      y: Math.min(Math.max(0, y), maxY),
    };
  };

  const handleLegendMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsLegendDragging(true);
    setLegendDragStart({
      x: e.clientX - legendPosition.x,
      y: e.clientY - legendPosition.y,
    });
  };

  // Toolbox drag handlers
  const handleToolboxMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsToolboxDragging(true);
    setToolboxDragStart({
      x: e.clientX - toolboxPosition.x,
      y: e.clientY - toolboxPosition.y,
    });
  };

  // Global mouse event listeners for legend dragging
  useEffect(() => {
    if (isLegendDragging) {
      const handleGlobalMouseMove = (e: MouseEvent) => {
        const newX = e.clientX - legendDragStart.x;
        const newY = e.clientY - legendDragStart.y;

        const constrained = clampToContainer(newX, newY);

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
  }, [isLegendDragging, legendDragStart]);

  // Global mouse event listeners for toolbox dragging
  useEffect(() => {
    if (isToolboxDragging) {
      const handleGlobalMouseMove = (e: MouseEvent) => {
        const newX = e.clientX - toolboxDragStart.x;
        const newY = e.clientY - toolboxDragStart.y;

        const constrained = clampToolboxToContainer(newX, newY);

        setToolboxPosition(constrained);
      };

      const handleGlobalMouseUp = () => {
        setIsToolboxDragging(false);
      };

      document.addEventListener("mousemove", handleGlobalMouseMove);
      document.addEventListener("mouseup", handleGlobalMouseUp);

      return () => {
        document.removeEventListener("mousemove", handleGlobalMouseMove);
        document.removeEventListener("mouseup", handleGlobalMouseUp);
      };
    }
  }, [isToolboxDragging, toolboxDragStart]);

  return (
    <div ref={containerRef} className="relative w-full h-full bg-gray-100">
      <div
        ref={scrollContainerRef}
        className="relative overflow-auto w-full h-full"
        style={{
          cursor: isEditing
            ? hoverAddPoint
              ? "copy"
              : draggingPointIndex !== null
                ? "grabbing"
                : "crosshair"
            : "pointer",
          display: "flex",
          alignItems: zoom === "fit" ? "center" : "flex-start",
          justifyContent: zoom === "fit" ? "center" : "flex-start",
        }}
      >
        <canvas
          ref={canvasRef}
          style={{
            width: `${canvasStyleWidth}px`,
            height: `${canvasStyleHeight}px`,
            maxWidth: "none",
          }}
          onClick={handleCanvasClick}
          onMouseDown={handleCanvasMouseDown}
          onMouseLeave={handleCanvasMouseLeave}
          onMouseMove={handleCanvasMouseMove}
          onMouseUp={handleCanvasMouseUp}
        />
      </div>

      {/* Legend Panel */}
      <div
        className="absolute bg-white rounded-lg shadow-lg border border-gray-200 p-3 select-none"
        style={{
          left: `${legendPosition.x}px`,
          top: `${legendPosition.y}px`,
          width: LEGEND_WIDTH,
          minHeight: LEGEND_HEIGHT,
          zIndex: 30,
        }}
      >
        {/* Drag Handle */}
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">
            {t("legend")}
          </span>
          <button
            aria-label="Drag to move legend"
            className="text-gray-400 p-1 rounded hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
            style={{
              cursor: isLegendDragging ? "grabbing" : "grab",
            }}
            type="button"
            onMouseDown={handleLegendMouseDown}
          >
            <svg fill="currentColor" height="16" viewBox="0 0 16 16" width="16">
              <path d="M3 2h2v2H3V2zm4 0h2v2H7V2zm4 0h2v2h-2V2zM3 6h2v2H3V6zm4 0h2v2H7V6zm4 0h2v2h-2V6zM3 10h2v2H3v-2zm4 0h2v2H7v-2zm4 0h2v2h-2v-2z" />
            </svg>
          </button>
        </div>

        {/* Legend Items */}
        <div className="space-y-2">
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              checked={showTableFigures}
              className="w-4 h-4 text-blue-500 border-gray-300 rounded focus:ring-blue-500"
              type="checkbox"
              onChange={(e) => {
                e.stopPropagation();
                setShowTableFigures(e.target.checked);
              }}
            />
            <span
              className="flex items-center gap-1 text-white text-sm px-2 py-1 rounded border-2"
              style={{
                borderColor: "#3b82f6",
                backgroundColor: "#3b82f6",
              }}
            >
              {t("figure")}
            </span>
          </label>

          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              checked={showEquipments}
              className="w-4 h-4 text-purple-500 border-gray-300 rounded focus:ring-purple-500"
              type="checkbox"
              onChange={(e) => {
                e.stopPropagation();
                setShowEquipments(e.target.checked);
              }}
            />
            <span
              className="flex items-center gap-1 text-white text-sm px-2 py-1 rounded border-2"
              style={{
                borderColor: "#8b5cf6",
                backgroundColor: "#8b5cf6",
              }}
            >
              {t("equipment")}
            </span>
          </label>

          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              checked={showRooms}
              className="w-4 h-4 text-green-500 border-gray-300 rounded focus:ring-green-500"
              type="checkbox"
              onChange={(e) => {
                e.stopPropagation();
                setShowRooms(e.target.checked);
              }}
            />
            <span
              className="flex items-center gap-1 text-white text-sm px-2 py-1 rounded border-2"
              style={{
                borderColor: "#10b981",
                backgroundColor: "#10b981",
              }}
            >
              {t("room")}
            </span>
          </label>
        </div>
      </div>

      {/* Toolbox */}
      {selectedPolygonId && !isEditing && !showDeleteConfirm && (
        <div
          ref={toolboxRef}
          className="absolute bg-white shadow-lg rounded-lg border border-gray-300 p-2 flex items-center gap-3 z-50 select-none"
          style={{
            left: `${toolboxPosition.x}px`,
            top: `${toolboxPosition.y}px`,
          }}
        >
          <div className="flex items-center gap-2">
            <button
              className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-gray-100 hover:bg-gray-200 rounded transition-colors"
              onClick={handleEditClick}
            >
              {t("edit")}
            </button>
            <button
              className="px-3 py-1.5 text-sm font-medium text-red-600 bg-red-50 hover:bg-red-100 rounded transition-colors"
              onClick={handleDeleteClick}
            >
              {t("delete")}
            </button>
          </div>
          <div className="h-6 w-px bg-gray-300" />
          <button
            className="px-3 py-1.5 text-sm font-medium text-blue-600 bg-blue-50 hover:bg-blue-100 rounded transition-colors"
            onClick={handleOpenClick}
          >
            {t("open")}
          </button>
          <button
            aria-label="Drag to move toolbox"
            className="text-gray-400 p-1 rounded hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
            style={{
              cursor: isToolboxDragging ? "grabbing" : "grab",
            }}
            type="button"
            onMouseDown={handleToolboxMouseDown}
          >
            <svg fill="currentColor" height="16" viewBox="0 0 16 16" width="16">
              <path d="M3 2h2v2H3V2zm4 0h2v2H7V2zm4 0h2v2h-2V2zM3 6h2v2H3V6zm4 0h2v2H7V6zm4 0h2v2h-2V6zM3 10h2v2H3v-2zm4 0h2v2H7v-2zm4 0h2v2h-2v-2z" />
            </svg>
          </button>
        </div>
      )}

      {/* Edit mode buttons */}
      {selectedPolygonId && isEditing && (
        <div
          ref={toolboxRef}
          className="absolute bg-white shadow-lg rounded-lg border border-gray-300 p-2 flex items-center gap-2 z-50 select-none"
          style={{
            left: `${toolboxPosition.x}px`,
            top: `${toolboxPosition.y}px`,
          }}
        >
          <button
            className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-white bg-green-600 hover:bg-green-700 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={isSaving}
            onClick={handleSaveClick}
          >
            {t("save")}
            {isSaving && (
              <div className="animate-spin" style={{ width: 16, height: 16 }}>
                <svg
                  fill="none"
                  stroke="currentColor"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth="2"
                  viewBox="0 0 24 24"
                  xmlns="http://www.w3.org/2000/svg"
                >
                  <circle cx="12" cy="12" opacity="0.25" r="10" />
                  <path
                    d="M12 2a10 10 0 0 1 10 10"
                    opacity="0.75"
                    strokeLinecap="round"
                  />
                </svg>
              </div>
            )}
          </button>
          <button
            className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-gray-100 hover:bg-gray-200 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={isSaving}
            onClick={handleCancelClick}
          >
            {t("cancel")}
          </button>
          <button
            aria-label="Drag to move toolbox"
            className="text-gray-400 p-1 rounded hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
            style={{
              cursor: isToolboxDragging ? "grabbing" : "grab",
            }}
            type="button"
            onMouseDown={handleToolboxMouseDown}
          >
            <svg fill="currentColor" height="16" viewBox="0 0 16 16" width="16">
              <path d="M3 2h2v2H3V2zm4 0h2v2H7V2zm4 0h2v2h-2V2zM3 6h2v2H3V6zm4 0h2v2H7V6zm4 0h2v2h-2V6zM3 10h2v2H3v-2zm4 0h2v2H7v-2zm4 0h2v2h-2v-2z" />
            </svg>
          </button>
        </div>
      )}

      {/* Delete confirmation buttons */}
      {selectedPolygonId && showDeleteConfirm && (
        <div
          ref={toolboxRef}
          className="absolute bg-white shadow-lg rounded-lg border border-gray-300 p-3 flex flex-col gap-2 z-50 select-none"
          style={{
            left: `${toolboxPosition.x}px`,
            top: `${toolboxPosition.y}px`,
          }}
        >
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-gray-700">
              Are you sure you want to delete this polygon?
            </p>
            <button
              aria-label="Drag to move toolbox"
              className="text-gray-400 p-1 rounded hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-500 ml-2"
              style={{
                cursor: isToolboxDragging ? "grabbing" : "grab",
              }}
              type="button"
              onMouseDown={handleToolboxMouseDown}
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
          <div className="flex items-center gap-2">
            <button
              className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-white bg-red-600 hover:bg-red-700 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={isDeleting}
              onClick={handleConfirmDelete}
            >
              Confirm
              {isDeleting && (
                <div className="animate-spin" style={{ width: 16, height: 16 }}>
                  <svg
                    fill="none"
                    stroke="currentColor"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="2"
                    viewBox="0 0 24 24"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <circle cx="12" cy="12" opacity="0.25" r="10" />
                    <path
                      d="M12 2a10 10 0 0 1 10 10"
                      opacity="0.75"
                      strokeLinecap="round"
                    />
                  </svg>
                </div>
              )}
            </button>
            <button
              className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-gray-100 hover:bg-gray-200 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={isDeleting}
              onClick={handleCancelDelete}
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

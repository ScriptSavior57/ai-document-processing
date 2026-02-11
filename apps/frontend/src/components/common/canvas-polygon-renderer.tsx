"use client";

import React, { useState, useCallback, useRef, useEffect } from "react";
import { createRoot, Root } from "react-dom/client";
import { Line, Circle, Group, Rect as KonvaRect } from "react-konva";
import Konva from "konva";

import PolygonMenu from "./polygon-menu";

interface CanvasPolygonRendererProps {
  id?: string;
  relationId?: string;
  points: number[];
  fillColor?: string;
  strokeColor?: string;
  type?: "figure" | "equipment" | "room";
  isHighlighted?: boolean;
  highlightIds?: string[];
  containerRef?: React.RefObject<HTMLDivElement>;
  isAnyPolygonEditing?: boolean; // Flag to prevent clicks when any polygon is editing
  onEdit?: (relationId: string, newPoints: number[]) => Promise<void>;
  onDelete?: (
    relationId: string,
    type: "figure" | "equipment" | "room",
  ) => Promise<void>;
  onClick?: (e: any) => void;
  onMouseEnter?: (e: any) => void;
  onMouseLeave?: (e: any) => void;
  onEditModeChange?: (isEditing: boolean) => void; // Callback when edit mode changes
}

export const CanvasPolygonRenderer: React.FC<CanvasPolygonRendererProps> = ({
  id,
  relationId,
  points,
  fillColor = "rgba(59, 130, 246, 0.3)",
  strokeColor = "#3b82f6",
  type = "figure",
  isHighlighted = false,
  highlightIds: _highlightIds = [],
  containerRef,
  isAnyPolygonEditing = false,
  onEdit,
  onDelete,
  onClick,
  onMouseEnter,
  onMouseLeave,
  onEditModeChange,
}) => {
  const [isHovered, setIsHovered] = useState(false);
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [currentPoints, setCurrentPoints] = useState(points);
  const [selectedPointIndex, setSelectedPointIndex] = useState<number | null>(
    null,
  );
  const [isDraggingPoint, setIsDraggingPoint] = useState(false);
  const [isEditLoading, setIsEditLoading] = useState(false);
  const [isDeleteLoading, setIsDeleteLoading] = useState(false);
  const menuRootRef = useRef<Root | null>(null);
  const menuElementRef = useRef<HTMLDivElement | null>(null);
  const currentPointsRef = useRef<number[]>(points);
  const hoverTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  // Animation refs for highlight feature
  const polygonLineRef = useRef<any>(null);
  const animationRef = useRef<Konva.Tween | null>(null);

  React.useEffect(() => {
    setCurrentPoints(points);
  }, [points]);

  // Keep ref in sync with state
  React.useEffect(() => {
    currentPointsRef.current = currentPoints;
  }, [currentPoints]);

  // Improved highlight animation with border animation
  const animateHighlight = useCallback(async () => {
    if (!polygonLineRef.current || !isHighlighted) return;

    const originalStroke = strokeColor;
    const originalFill = fillColor;
    const originalStrokeWidth = 2;

    // Stop any existing animation
    if (animationRef.current) {
      animationRef.current.destroy();
      animationRef.current = null;
    }

    // Create pulsing animation with border effects
    const createPulseAnimation = (iteration: number): Promise<void> => {
      return new Promise((resolve) => {
        // Animate to highlighted state
        const toHighlight = new Konva.Tween({
          node: polygonLineRef.current,
          duration: 0.6,
          strokeWidth: 8,
          stroke: "red",
          fill: "rgba(255, 0, 0, 0.2)",
          easing: Konva.Easings.EaseInOut,
          onFinish: () => {
            // Animate back to normal state
            const toNormal = new Konva.Tween({
              node: polygonLineRef.current,
              duration: 0.4,
              strokeWidth: originalStrokeWidth,
              stroke: originalStroke,
              fill: originalFill,
              easing: Konva.Easings.EaseInOut,
              onFinish: () => {
                if (iteration < 4) {
                  // Continue pulsing
                  createPulseAnimation(iteration + 1).then(resolve);
                } else {
                  // Final state - keep slightly highlighted
                  const finalTween = new Konva.Tween({
                    node: polygonLineRef.current,
                    duration: 0.3,
                    strokeWidth: 3,
                    stroke: originalStroke,
                    fill: originalFill,
                    easing: Konva.Easings.EaseOut,
                    onFinish: resolve,
                  });

                  animationRef.current = finalTween;
                  finalTween.play();
                }
              },
            });

            animationRef.current = toNormal;
            toNormal.play();
          },
        });

        animationRef.current = toHighlight;
        toHighlight.play();
      });
    };

    try {
      await createPulseAnimation(0);
    } catch (error) {
      console.error("Highlight animation error:", error);
    }
  }, [isHighlighted, strokeColor, fillColor]);

  React.useEffect(() => {
    if (isHighlighted) {
      animateHighlight();
    } else {
      // Reset to normal state when not highlighted
      if (animationRef.current) {
        animationRef.current.destroy();
        animationRef.current = null;
      }
    }

    // Cleanup on unmount
    return () => {
      if (animationRef.current) {
        animationRef.current.destroy();
        animationRef.current = null;
      }
    };
  }, [isHighlighted, animateHighlight]);

  // Notify parent when edit mode changes
  React.useEffect(() => {
    onEditModeChange?.(isEditing);
  }, [isEditing, onEditModeChange]);

  // Cleanup hover timeout on unmount
  React.useEffect(() => {
    return () => {
      if (hoverTimeoutRef.current) {
        clearTimeout(hoverTimeoutRef.current);
      }
    };
  }, []);

  const pointsToArray = (flatPoints: number[]): [number, number][] => {
    const result: [number, number][] = [];

    for (let i = 0; i < flatPoints.length; i += 2) {
      result.push([flatPoints[i], flatPoints[i + 1]]);
    }

    return result;
  };

  const calculateBoundingBox = () => {
    const coords = pointsToArray(currentPoints);

    if (coords.length === 0) return { minX: 0, minY: 0, maxX: 0, maxY: 0 };

    let minX = Infinity,
      minY = Infinity,
      maxX = -Infinity,
      maxY = -Infinity;

    coords.forEach(([x, y]) => {
      minX = Math.min(minX, x);
      minY = Math.min(minY, y);
      maxX = Math.max(maxX, x);
      maxY = Math.max(maxY, y);
    });

    return { minX, minY, maxX, maxY };
  };

  const closeMenu = useCallback(() => {
    if (menuRootRef.current) {
      menuRootRef.current.unmount();
      menuRootRef.current = null;
    }
    if (menuElementRef.current?.parentNode) {
      menuElementRef.current.parentNode.removeChild(menuElementRef.current);
      menuElementRef.current = null;
    }
    setIsMenuOpen(false);
  }, []);

  const handleEditClick = useCallback(() => {
    // Prevent entering edit mode if any other polygon is editing
    if (isAnyPolygonEditing) {
      console.log("Cannot enter edit mode: another polygon is editing");
      setIsMenuOpen(false);
      closeMenu();

      return;
    }

    setIsEditing(true);
    setIsMenuOpen(true); // Keep menu open to show Save/Cancel buttons
    setIsHovered(true);
  }, [isAnyPolygonEditing, closeMenu]);

  const handleDeleteClick = useCallback(() => {
    setIsMenuOpen(true);
  }, []);

  const handleDeleteConfirm = useCallback(async () => {
    if (relationId && onDelete) {
      try {
        setIsDeleteLoading(true);

        // Ensure loading indicator is visible for at least 500ms
        await Promise.all([
          onDelete(relationId, type),
          new Promise((resolve) => setTimeout(resolve, 500)),
        ]);

        setIsDeleteLoading(false);
        // Note: Canvas will refresh when parent component re-renders after successful deletion
        // Give time for the loading state to propagate before closing
        setTimeout(() => {
          closeMenu();
        }, 100);
      } catch (error) {
        console.error("Failed to delete polygon:", error);
        setIsDeleteLoading(false);
      }
    }
  }, [relationId, type, onDelete, closeMenu]);

  const handleMenuClick = (e: any) => {
    // Prevent event bubbling
    if (e.cancelBubble !== undefined) {
      e.cancelBubble = true;
    }
    if (e.evt) {
      e.evt.stopPropagation?.();
      e.evt.preventDefault?.();
    }

    // Get stage and pointer position from Konva event
    try {
      const stage = e.target?.getStage?.();

      if (stage && containerRef?.current) {
        const rect = containerRef.current.getBoundingClientRect();
        const posX = rect.left;
        const posY = rect.top;

        // Clean up any existing menu first
        if (menuRootRef.current) {
          menuRootRef.current.unmount();
          menuRootRef.current = null;
        }
        if (menuElementRef.current?.parentNode) {
          menuElementRef.current.parentNode.removeChild(menuElementRef.current);
          menuElementRef.current = null;
        }

        // Create new menu element
        menuElementRef.current = document.createElement("div");
        menuElementRef.current.id = relationId || id || "";
        containerRef.current.appendChild(menuElementRef.current);
        menuRootRef.current = createRoot(menuElementRef.current);

        // Render menu
        menuRootRef.current.render(
          <PolygonMenu
            isDeleteLoading={isDeleteLoading}
            isEditLoading={isEditLoading}
            x={posX}
            y={posY}
            onClose={closeMenu}
            onDelete={handleDeleteClick}
            onDeleteCancel={closeMenu}
            onDeleteConfirm={handleDeleteConfirm}
            onEdit={handleEditClick}
            onEditCancel={handleEditCancel}
            onEditConfirm={() => handleEditConfirm()}
          />,
        );

        setIsMenuOpen(true);
      }
    } catch (error) {
      console.error("Error handling menu click:", error);
    }
  };

  const handleEditConfirm = useCallback(async () => {
    try {
      const latestPoints = currentPointsRef.current;

      if (relationId && onEdit) {
        setIsEditLoading(true);

        // Ensure loading indicator is visible for at least 500ms
        await Promise.all([
          onEdit(relationId, latestPoints),
          new Promise((resolve) => setTimeout(resolve, 500)),
        ]);

        setIsEditLoading(false);
        // Give time for the loading state to propagate before closing
        setTimeout(() => {
          setIsEditing(false);
          setIsHovered(false);
          setSelectedPointIndex(null);
          closeMenu();
        }, 100);
      }
    } catch (error) {
      console.error("Failed to update polygon:", error);
      setIsEditLoading(false);
      alert("Failed to update polygon");
    }
  }, [relationId, onEdit, closeMenu]);

  const handleEditCancel = useCallback(() => {
    // Reset to original points
    setCurrentPoints(points);
    setIsEditing(false);
    setIsHovered(false);
    setSelectedPointIndex(null);
    closeMenu();
  }, [points, closeMenu]);

  const handlePolygonMouseEnter = useCallback(
    (e: any) => {
      // Clear any pending hide timeout
      if (hoverTimeoutRef.current) {
        clearTimeout(hoverTimeoutRef.current);
        hoverTimeoutRef.current = null;
      }

      if (!isEditing) {
        setIsHovered(true);
        onMouseEnter?.(e);
      }
    },
    [isEditing, onMouseEnter],
  );

  const handlePolygonMouseLeave = useCallback(
    (e: any) => {
      // Keep showing menu button if menu is open
      if (isMenuOpen) {
        onMouseLeave?.(e);

        return;
      }

      if (!isEditing) {
        // Add delay before hiding to allow mouse to reach menu button
        hoverTimeoutRef.current = setTimeout(() => {
          setIsHovered(false);
        }, 300); // 300ms delay
      }
      onMouseLeave?.(e);
    },
    [isMenuOpen, isEditing, onMouseLeave],
  );

  const handleMenuButtonMouseEnter = useCallback((e: any) => {
    e.cancelBubble = true;

    // Clear any pending hide timeout
    if (hoverTimeoutRef.current) {
      clearTimeout(hoverTimeoutRef.current);
      hoverTimeoutRef.current = null;
    }

    setIsHovered(true);
    // Change cursor to pointer
    const stage = e.target?.getStage?.();

    if (stage) {
      stage.container().style.cursor = "pointer";
    }
  }, []);

  const handleMenuButtonMouseLeave = useCallback(
    (e: any) => {
      e.cancelBubble = true;

      if (!isMenuOpen) {
        // Add delay before hiding
        hoverTimeoutRef.current = setTimeout(() => {
          setIsHovered(false);
        }, 200); // Shorter delay when leaving button
      }

      // Reset cursor
      const stage = e.target?.getStage?.();

      if (stage) {
        stage.container().style.cursor = "default";
      }
    },
    [isMenuOpen],
  );

  const handlePointDragStart = useCallback(() => {
    setIsDraggingPoint(true);
  }, []);

  const handlePointDragEnd = useCallback(() => {
    setIsDraggingPoint(false);
  }, []);

  const handlePointDragMove = useCallback(
    (index: number, e: any) => {
      if (!isEditing) return;

      // Get coordinates from the dragged point
      const stageX = e.target.x();
      const stageY = e.target.y();

      const newPoints = [...currentPoints];

      newPoints[index * 2] = stageX;
      newPoints[index * 2 + 1] = stageY;

      setCurrentPoints(newPoints);
    },
    [isEditing, currentPoints],
  );

  const pointToSegmentDistance = (
    px: number,
    py: number,
    x1: number,
    y1: number,
    x2: number,
    y2: number,
  ): number => {
    const A = px - x1;
    const B = py - y1;
    const C = x2 - x1;
    const D = y2 - y1;

    const dot = A * C + B * D;
    const lenSq = C * C + D * D;
    let param = -1;

    if (lenSq !== 0) param = dot / lenSq;

    let xx, yy;

    if (param < 0) {
      xx = x1;
      yy = y1;
    } else if (param > 1) {
      xx = x2;
      yy = y2;
    } else {
      xx = x1 + param * C;
      yy = y1 + param * D;
    }

    const dx = px - xx;
    const dy = py - yy;

    return Math.sqrt(dx * dx + dy * dy);
  };

  // Check if a click is already on or near an existing point
  const isNearExistingPoint = useCallback(
    (px: number, py: number, threshold: number = 5) => {
      const coords = pointsToArray(currentPoints);

      for (const [x, y] of coords) {
        const dist = Math.sqrt((px - x) ** 2 + (py - y) ** 2);

        if (dist <= threshold) {
          return true;
        }
      }

      return false;
    },
    [currentPoints],
  );

  // tryInsertPoint: shared logic to attempt inserting a point at DOM pixel coords
  const tryInsertPoint = useCallback(
    (px: number, py: number) => {
      try {
        console.log("tryInsertPoint called", { px, py, isEditing });

        if (!isEditing) return false;

        const coords = pointsToArray(currentPoints);

        if (coords.length < 2) return false;

        // Check if click is already on or very close to an existing point
        if (isNearExistingPoint(px, py, 5)) {
          console.log("Click is near existing point, skipping insertion");

          return false;
        }

        let insertIndex = 0;
        let minDistance = Infinity;

        for (let i = 0; i < coords.length; i++) {
          const nextIndex = (i + 1) % coords.length;
          const [x1, y1] = coords[i];
          const [x2, y2] = coords[nextIndex];

          const dist = pointToSegmentDistance(px, py, x1, y1, x2, y2);

          if (dist < minDistance) {
            minDistance = dist;
            insertIndex = nextIndex;
          }
        }

        const threshold = 10; // px

        console.log("Nearest segment:", {
          insertIndex,
          minDistance,
          threshold,
        });

        if (minDistance < threshold) {
          const newPoints = [...currentPoints];

          newPoints.splice(insertIndex * 2, 0, px, py);
          setCurrentPoints(newPoints);
          console.log("Point added successfully!", {
            insertIndex,
            newPointsCount: newPoints.length / 2,
          });

          return true;
        }

        return false;
      } catch (err) {
        console.error("tryInsertPoint failed:", err);

        return false;
      }
    },
    [currentPoints, isEditing, pointToSegmentDistance, isNearExistingPoint],
  );

  // Native container click listener active only during edit mode.
  useEffect(() => {
    if (!containerRef?.current || !isEditing) return;

    const container = containerRef.current;

    const handler = (ev: MouseEvent) => {
      try {
        const rect = container.getBoundingClientRect();
        const x = ev.clientX - rect.left;
        const y = ev.clientY - rect.top;

        // Attempt insertion using the same helper as Konva clicks
        tryInsertPoint(x, y);
      } catch {
        // swallow
      }
    };

    container.addEventListener("click", handler);

    return () => {
      container.removeEventListener("click", handler);
    };
  }, [containerRef, isEditing, tryInsertPoint]);

  const handlePolygonClick = useCallback(
    (e: any) => {
      // Prevent clicks if any polygon is in edit mode (including this one)
      if (isAnyPolygonEditing) {
        e.cancelBubble = true;

        return;
      }

      if (!isEditing || isDraggingPoint) {
        // Regular click when not editing
        if (!isEditing) {
          onClick?.(e);
        }

        return;
      }

      // In edit mode - single click on line adds a new point
      e.cancelBubble = true;

      // If this click is part of a double-click (detail > 1), ignore
      // so double-click actions (like removing a point) don't also add a point.
      if (e?.evt && typeof e.evt.detail === "number" && e.evt.detail > 1) {
        return;
      }

      // Prefer DOM client coordinates relative to the container for robust mapping
      let clientX: number | null = null;
      let clientY: number | null = null;

      if (e?.evt && typeof e.evt.clientX === "number") {
        clientX = e.evt.clientX;
        clientY = e.evt.clientY;
      } else {
        const stage = e.target.getStage();
        const pointerPos = stage.getPointerPosition();

        if (pointerPos) {
          clientX = pointerPos.x;
          clientY = pointerPos.y;
        }
      }

      if (clientX === null || clientY === null || !containerRef?.current) {
        console.log("Cannot determine click coordinates");

        return;
      }

      const rect = containerRef.current.getBoundingClientRect();

      // px/py are DOM pixels relative to the container
      const px = clientX - rect.left;
      const py = clientY - rect.top;

      // Delegate insertion to shared helper
      tryInsertPoint(px, py);
    },
    [isEditing, isDraggingPoint, onClick, isAnyPolygonEditing, tryInsertPoint],
  );

  const handlePointClick = useCallback(
    (index: number, e: any) => {
      if (!isEditing) return;

      e.cancelBubble = true;

      const coords = pointsToArray(currentPoints);

      if (e.evt.detail === 2 && coords.length > 3) {
        // Double-click: remove the clicked point and all points within 1px radius
        const [clickedX, clickedY] = coords[index];
        const newPoints: number[] = [];

        for (let i = 0; i < coords.length; i++) {
          const [x, y] = coords[i];
          const dist = Math.sqrt((x - clickedX) ** 2 + (y - clickedY) ** 2);

          // Keep points that are more than 1px away
          if (dist > 1) {
            newPoints.push(x, y);
          }
        }

        // Only update if we have at least 3 points remaining
        if (newPoints.length >= 6) {
          setCurrentPoints(newPoints);
          setSelectedPointIndex(null);
          console.log("Points removed. Remaining:", newPoints.length / 2);
        } else {
          console.log(
            "Cannot remove point: would result in less than 3 points",
          );
        }
      } else {
        setSelectedPointIndex(index);
      }
    },
    [isEditing, currentPoints],
  );

  const coords = pointsToArray(currentPoints);
  const bbox = calculateBoundingBox();

  // Move group to top when editing or hovered
  const groupRef = useRef<any>(null);

  React.useEffect(() => {
    if (groupRef.current) {
      if (isEditing) {
        groupRef.current.moveToTop();
      } else if (isHovered) {
        groupRef.current.moveToTop();
      }
    }
  }, [isEditing, isHovered]);

  // Re-render menu when loading states change
  React.useEffect(() => {
    if (
      isMenuOpen &&
      menuRootRef.current &&
      menuElementRef.current &&
      containerRef?.current
    ) {
      const rect = containerRef.current.getBoundingClientRect();
      const posX = rect.left;
      const posY = rect.top;

      menuRootRef.current.render(
        <PolygonMenu
          isDeleteLoading={isDeleteLoading}
          isEditLoading={isEditLoading}
          x={posX}
          y={posY}
          onClose={closeMenu}
          onDelete={handleDeleteClick}
          onDeleteCancel={closeMenu}
          onDeleteConfirm={handleDeleteConfirm}
          onEdit={handleEditClick}
          onEditCancel={handleEditCancel}
          onEditConfirm={() => handleEditConfirm()}
        />,
      );
    }
  }, [
    isEditLoading,
    isDeleteLoading,
    isMenuOpen,
    containerRef,
    closeMenu,
    handleDeleteClick,
    handleDeleteConfirm,
    handleEditClick,
    handleEditCancel,
    handleEditConfirm,
  ]);

  return (
    <>
      <Group ref={groupRef}>
        {/* Full canvas overlay when in edit mode to block other interactions */}
        {isEditing && (
          <KonvaRect
            fill="rgba(0, 0, 0, 0.01)"
            height={20000}
            listening={false}
            width={20000}
            x={-10000}
            y={-10000}
          />
        )}

        {/* Polygon Line - handles its own mouse events for better hit detection */}
        {coords.length >= 3 && (
          <Line
            ref={polygonLineRef}
            closed
            fill={fillColor}
            hitStrokeWidth={isEditing ? 0 : 10}
            listening={true}
            opacity={
              isAnyPolygonEditing && !isEditing
                ? 0.2
                : isHovered || isEditing
                  ? 0.6
                  : 0.5
            }
            points={currentPoints}
            stroke={strokeColor}
            strokeWidth={isHovered || isEditing ? 3 : 2}
            onClick={handlePolygonClick}
            onMouseEnter={handlePolygonMouseEnter}
            onMouseLeave={handlePolygonMouseLeave}
          />
        )}

        {/* Edit Mode - Control Points */}
        {isEditing &&
          coords.map(([x, y], i) => {
            const stageX = x;
            const stageY = y;

            return (
              <Circle
                key={`point-${i}`}
                draggable
                fill={selectedPointIndex === i ? "orange" : "red"}
                radius={6}
                stroke="white"
                strokeWidth={2}
                x={stageX}
                y={stageY}
                onClick={(e) => handlePointClick(i, e)}
                onDragEnd={handlePointDragEnd}
                onDragMove={(e) => handlePointDragMove(i, e)}
                onDragStart={handlePointDragStart}
                onMouseEnter={(e) => {
                  const stage = e.target.getStage();

                  if (stage) {
                    stage.container().style.cursor = "pointer";
                  }
                }}
                onMouseLeave={(e) => {
                  const stage = e.target.getStage();

                  if (stage) {
                    stage.container().style.cursor = "default";
                  }
                }}
              />
            );
          })}

        {/* Menu Button - positioned at top-right corner of bounding box */}
        {(isHovered || isMenuOpen) && !isEditing && !isAnyPolygonEditing && (
          <Group>
            <Circle
              fill="white"
              listening={true}
              radius={9}
              stroke="#d1d5db"
              strokeWidth={1.5}
              x={bbox.maxX - 8}
              y={bbox.minY + 8}
              onClick={handleMenuClick}
              onMouseEnter={handleMenuButtonMouseEnter}
              onMouseLeave={handleMenuButtonMouseLeave}
            />
            {/* Three dots menu icon */}
            <Circle
              fill="#6b7280"
              listening={false}
              radius={1}
              x={bbox.maxX - 12}
              y={bbox.minY + 9}
            />
            <Circle
              fill="#6b7280"
              listening={false}
              radius={1}
              x={bbox.maxX - 8}
              y={bbox.minY + 9}
            />
            <Circle
              fill="#6b7280"
              listening={false}
              radius={1}
              x={bbox.maxX - 4}
              y={bbox.minY + 9}
            />
          </Group>
        )}
      </Group>

      {/* Edit buttons and menu are rendered outside using useEffect and createRoot */}
    </>
  );
};

export default CanvasPolygonRenderer;

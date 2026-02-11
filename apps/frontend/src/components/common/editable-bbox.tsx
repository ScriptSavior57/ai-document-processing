"use client";

import React, { useState, useRef, useCallback, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { useRouter } from "next/navigation";

interface Bbox {
  topleft: { x: number; y: number };
  bottomright: { x: number; y: number };
}

interface EditableBBoxProps {
  id: string;
  relationId?: string;
  name?: string;
  bbox: Bbox;
  color: string;
  type?: "figure" | "equipment" | "room" | "floor";
  link?: string;
  onEdit?: (
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
    newBbox: Bbox,
  ) => Promise<void>;
  onDelete?: (
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
  ) => Promise<void>;
  containerWidth: number;
  containerHeight: number;
  isHighlighted?: boolean;
}

export const EditableBBox: React.FC<EditableBBoxProps> = ({
  id,
  relationId,
  name,
  bbox,
  color,
  type = "figure",
  link,
  onEdit,
  onDelete,
  containerWidth,
  containerHeight,
  isHighlighted = false,
}) => {
  const { t } = useTranslation("common");
  const router = useRouter();
  const [isHovered, setIsHovered] = useState(false);
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [isDragging, setIsDragging] = useState(false);
  const [isResizing, setIsResizing] = useState(false);
  const [currentBbox, setCurrentBbox] = useState(bbox);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [resizeHandle, setResizeHandle] = useState<string>("");
  const [highlightDone, setHighlightDone] = useState(true);
  const bboxRef = useRef<HTMLDivElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  const { topleft, bottomright } = currentBbox;

  // Convert relative coordinates to pixel coordinates
  // const pixelLeft = topleft.x * containerWidth;
  // const pixelTop = topleft.y * containerHeight;
  // const pixelWidth = (bottomright.x - topleft.x) * containerWidth;
  // const pixelHeight = (bottomright.y - topleft.y) * containerHeight;

  const handleMouseEnter = () => {
    if (!isEditing) {
      setIsHovered(true);
    }
  };

  const handleMouseLeave = () => {
    if (!isMenuOpen && !isEditing) {
      setIsHovered(false);
    }
  };

  const handleMenuClick = useCallback(
    (e: React.MouseEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setIsMenuOpen(!isMenuOpen);
    },
    [isMenuOpen],
  );

  const handleEditClick = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsEditing(true);
    setIsMenuOpen(false);
    setIsHovered(true);
  }, []);

  const handleDeleteClick = useCallback(
    async (e: React.MouseEvent) => {
      e.preventDefault();
      e.stopPropagation();
      if (relationId && onDelete) {
        try {
          await onDelete(relationId, type);
        } catch (error) {
          console.error("Failed to delete bbox:", error);
        }
      }
      setIsMenuOpen(false);
    },
    [relationId, type, onDelete],
  );

  const handleConfirmEdit = useCallback(
    async (e?: React.MouseEvent) => {
      if (e) {
        e.preventDefault();
        e.stopPropagation();
      }
      if (relationId && onEdit) {
        try {
          await onEdit(relationId, type, currentBbox);
          setIsEditing(false);
          setIsHovered(false);
        } catch (error) {
          console.error("Failed to update bbox:", error);
          // Revert changes on error
          setCurrentBbox(bbox);
        }
      }
    },
    [relationId, type, currentBbox, onEdit, bbox],
  );

  const handleCancelEdit = useCallback(
    (e?: React.MouseEvent) => {
      if (e) {
        e.preventDefault();
        e.stopPropagation();
      }
      setCurrentBbox(bbox);
      setIsEditing(false);
      setIsHovered(false);
    },
    [bbox],
  );

  const handleBBoxClick = useCallback(
    (e: React.MouseEvent) => {
      // Only navigate if not editing and link exists
      if (!isEditing && link) {
        e.preventDefault();
        e.stopPropagation();
        router.push(link);
      }
    },
    [isEditing, link, router],
  );

  const handleMouseDown = useCallback(
    (e: React.MouseEvent, handle?: string) => {
      if (!isEditing) return;

      e.preventDefault();
      e.stopPropagation();

      const rect = bboxRef.current?.getBoundingClientRect();

      if (!rect) return;

      setDragStart({
        x: e.clientX,
        y: e.clientY,
      });

      if (handle) {
        setIsResizing(true);
        setResizeHandle(handle);
      } else {
        setIsDragging(true);
      }
    },
    [isEditing],
  );

  const handleMouseMove = useCallback(
    (e: MouseEvent) => {
      if (!isEditing || (!isDragging && !isResizing)) return;

      const deltaX = (e.clientX - dragStart.x) / containerWidth;
      const deltaY = (e.clientY - dragStart.y) / containerHeight;

      if (isDragging) {
        // Move the entire bbox
        const newTopleft = {
          x: Math.max(
            0,
            Math.min(1 - (bottomright.x - topleft.x), topleft.x + deltaX),
          ),
          y: Math.max(
            0,
            Math.min(1 - (bottomright.y - topleft.y), topleft.y + deltaY),
          ),
        };
        const newBottomright = {
          x: newTopleft.x + (bottomright.x - topleft.x),
          y: newTopleft.y + (bottomright.y - topleft.y),
        };

        setCurrentBbox({
          topleft: newTopleft,
          bottomright: newBottomright,
        });
      } else if (isResizing) {
        // Resize based on handle
        let newTopleft = { ...topleft };
        let newBottomright = { ...bottomright };

        switch (resizeHandle) {
          case "nw":
            newTopleft.x = Math.max(
              0,
              Math.min(bottomright.x - 0.01, topleft.x + deltaX),
            );
            newTopleft.y = Math.max(
              0,
              Math.min(bottomright.y - 0.01, topleft.y + deltaY),
            );
            break;
          case "ne":
            newBottomright.x = Math.max(
              topleft.x + 0.01,
              Math.min(1, bottomright.x + deltaX),
            );
            newTopleft.y = Math.max(
              0,
              Math.min(bottomright.y - 0.01, topleft.y + deltaY),
            );
            break;
          case "sw":
            newTopleft.x = Math.max(
              0,
              Math.min(bottomright.x - 0.01, topleft.x + deltaX),
            );
            newBottomright.y = Math.max(
              topleft.y + 0.01,
              Math.min(1, bottomright.y + deltaY),
            );
            break;
          case "se":
            newBottomright.x = Math.max(
              topleft.x + 0.01,
              Math.min(1, bottomright.x + deltaX),
            );
            newBottomright.y = Math.max(
              topleft.y + 0.01,
              Math.min(1, bottomright.y + deltaY),
            );
            break;
        }

        setCurrentBbox({
          topleft: newTopleft,
          bottomright: newBottomright,
        });
      }

      setDragStart({ x: e.clientX, y: e.clientY });
    },
    [
      isEditing,
      isDragging,
      isResizing,
      dragStart,
      containerWidth,
      containerHeight,
      topleft,
      bottomright,
      resizeHandle,
    ],
  );

  const handleMouseUp = useCallback(() => {
    setIsDragging(false);
    setIsResizing(false);
    setResizeHandle("");
  }, []);

  // Add global mouse event listeners for dragging
  React.useEffect(() => {
    if (isDragging || isResizing) {
      document.addEventListener("mousemove", handleMouseMove);
      document.addEventListener("mouseup", handleMouseUp);

      return () => {
        document.removeEventListener("mousemove", handleMouseMove);
        document.removeEventListener("mouseup", handleMouseUp);
      };
    }
  }, [isDragging, isResizing, handleMouseMove, handleMouseUp]);

  // Add click-outside functionality for the menu
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        isMenuOpen &&
        menuRef.current &&
        !menuRef.current.contains(event.target as Node)
      ) {
        setIsMenuOpen(false);
      }
    };

    if (isMenuOpen) {
      document.addEventListener("mousedown", handleClickOutside);

      return () => {
        document.removeEventListener("mousedown", handleClickOutside);
      };
    }
  }, [isMenuOpen]);

  const style: React.CSSProperties = {
    position: "absolute",
    left: `${topleft.x * 100}%`,
    top: `${topleft.y * 100}%`,
    width: `${(bottomright.x - topleft.x) * 100}%`,
    height: `${(bottomright.y - topleft.y) * 100}%`,
    borderRadius: "0.25rem",
    // border: `2px solid ${color}`,
    // backgroundColor: `${color}33`,
    cursor: isEditing
      ? isDragging
        ? "grabbing"
        : "grab"
      : link
        ? "pointer"
        : "default",
    overflow: "visible", // Allow buttons to extend beyond BBOX boundaries
  };

  useEffect(() => {
    if (isHighlighted) {
      setHighlightDone(false);
      const timeout = setTimeout(() => {
        setHighlightDone(true);
      }, 5000);

      return () => clearTimeout(timeout);
    }
  }, [isHighlighted]);

  return (
    <div
      ref={bboxRef}
      aria-label={name || id}
      className={`${!isEditing && link ? "hover:shadow-lg" : ""}`}
      role={link ? "button" : "region"}
      style={{
        ...style,
        border: highlightDone ? `2px solid ${color}` : "4px solid red",
        backgroundColor: highlightDone ? `${color}33` : "transparent",
      }}
      tabIndex={link ? 0 : undefined}
      title={name || id}
      onClick={handleBBoxClick}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          handleBBoxClick(e as any);
        }
      }}
      onMouseDown={(e) => handleMouseDown(e)}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
    >
      {highlightDone ? null : (
        <div className="absolute inline-flex h-full w-full animate-ping bg-red-500" />
      )}
      {/* Menu Icon */}
      {(isHovered || isMenuOpen) && !isEditing && (
        <div
          className="absolute -top-1 -right-1 bg-white rounded-full shadow-md cursor-pointer hover:bg-gray-50 z-10"
          role="button"
          style={{ width: "24px", height: "24px" }}
          tabIndex={0}
          onClick={handleMenuClick}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              handleMenuClick(e as any);
            }
          }}
        >
          <svg
            className="w-4 h-4 text-gray-600 m-1"
            fill="currentColor"
            viewBox="0 0 20 20"
          >
            <path d="M10 6a2 2 0 110-4 2 2 0 010 4zM10 12a2 2 0 110-4 2 2 0 010 4zM10 18a2 2 0 110-4 2 2 0 010 4z" />
          </svg>
        </div>
      )}

      {/* Dropdown Menu */}
      {isMenuOpen && !isEditing && (
        <div
          ref={menuRef}
          className="absolute -top-1 -right-1 bg-white rounded-lg shadow-lg border z-20 min-w-24"
        >
          <button
            className="block w-full px-3 py-2 text-sm text-left hover:bg-gray-100 rounded-t-lg"
            onClick={handleEditClick}
          >
            {t("edit")}
          </button>
          <button
            className="block w-full px-3 py-2 text-sm text-left hover:bg-gray-100 text-red-600 rounded-b-lg"
            onClick={handleDeleteClick}
          >
            {t("delete")}
          </button>
        </div>
      )}

      {/* Edit Mode - Resize Handles */}
      {isEditing && (
        <>
          {/* Corner handles */}
          {["nw", "ne", "sw", "se"].map((handle) => (
            <div
              key={handle}
              aria-label={`${handle} handle`}
              className="absolute w-3 h-3 bg-white border-2 border-blue-500 rounded-full cursor-pointer z-10"
              role="button"
              style={{
                top: handle.includes("n") ? "-6px" : "auto",
                bottom: handle.includes("s") ? "-6px" : "auto",
                left: handle.includes("w") ? "-6px" : "auto",
                right: handle.includes("e") ? "-6px" : "auto",
                cursor: `${handle}-resize`,
              }}
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  handleMouseDown(e as any, handle);
                }
              }}
              onMouseDown={(e) => handleMouseDown(e, handle)}
            />
          ))}

          {/* Confirm/Cancel buttons - positioned to avoid width constraints */}
          <div
            className="absolute -bottom-10 left-0 flex gap-2 z-10 whitespace-nowrap"
            style={{ minWidth: "max-content" }}
          >
            <button
              className="px-3 py-1 bg-blue-500 text-white text-sm rounded hover:bg-blue-600 flex-shrink-0 whitespace-nowrap"
              style={{ minWidth: "max-content" }}
              onClick={handleConfirmEdit}
            >
              {t("save")}
            </button>
            <button
              className="px-3 py-1 bg-gray-500 text-white text-sm rounded hover:bg-gray-600 flex-shrink-0 whitespace-nowrap"
              style={{ minWidth: "max-content" }}
              onClick={handleCancelEdit}
            >
              {t("cancel")}
            </button>
          </div>
        </>
      )}
    </div>
  );
};

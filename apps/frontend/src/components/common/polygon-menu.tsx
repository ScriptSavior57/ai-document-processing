"use client";

import React, { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";

interface PolygonMenuProps {
  x: number;
  y: number;
  onEdit: () => void;
  onEditConfirm?: () => void;
  onEditCancel?: () => void;
  onDelete: () => void;
  onDeleteConfirm?: () => void;
  onDeleteCancel?: () => void;
  onClose: () => void;
  isEditLoading?: boolean;
  isDeleteLoading?: boolean;
}

export const PolygonMenu: React.FC<PolygonMenuProps> = ({
  x,
  y,
  onEdit,
  onEditConfirm,
  onEditCancel,
  onDelete,
  onDeleteConfirm,
  onDeleteCancel,
  onClose,
  isEditLoading = false,
  isDeleteLoading = false,
}) => {
  const { t } = useTranslation("common");
  const menuRef = useRef<HTMLDivElement>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  // Handle click-outside to close menu
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (
        menuRef.current &&
        !menuRef.current.contains(e.target as Node) &&
        !isEditing &&
        !isDeleting &&
        !isEditLoading &&
        !isDeleteLoading
      ) {
        onClose();
      }
    };

    document.addEventListener("mousedown", handleClickOutside);

    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [onClose, isEditing, isDeleting, isEditLoading, isDeleteLoading]);

  // Reset local state when loading completes
  useEffect(() => {
    if (!isEditLoading && !isDeleteLoading) {
      setIsEditing(false);
      setIsDeleting(false);
    }
  }, [isEditLoading, isDeleteLoading]);

  return (
    <div
      ref={menuRef}
      className="fixed bg-white rounded-lg shadow-md border border-gray-200 z-50"
      style={{
        left: `${x}px`,
        top: `${y}px`,
      }}
    >
      {isEditing || isDeleting ? (
        <>
          <button
            className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 rounded shadow-md transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={isEditLoading || isDeleteLoading}
            style={{ pointerEvents: "all" }}
            type="button"
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              if (isEditing) {
                onEditConfirm?.();
                // Don't reset local state immediately - let parent control via loading state
              } else if (isDeleting) {
                onDeleteConfirm?.();
                // Don't reset local state immediately - let parent control via loading state
              }
            }}
            onMouseDown={(e) => {
              e.preventDefault();
              e.stopPropagation();
            }}
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                d="M5 13l4 4L19 7"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
              />
            </svg>
            {t("save")}
            {(isEditLoading || isDeleteLoading) && (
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
            className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 rounded shadow-md border border-gray-300 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={isEditLoading || isDeleteLoading}
            style={{ pointerEvents: "all" }}
            type="button"
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              if (isEditing) {
                setIsEditing(false);
                onEditCancel?.(); // Call after resetting local state
              } else if (isDeleting) {
                setIsDeleting(false);
                onDeleteCancel?.(); // Call after resetting local state
              }
            }}
            onMouseDown={(e) => {
              e.preventDefault();
              e.stopPropagation();
            }}
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                d="M6 18L18 6M6 6l12 12"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
              />
            </svg>
            {t("cancel")}
          </button>
        </>
      ) : (
        <>
          <button
            className="flex w-full items-center gap-2 px-3 py-2 text-sm text-left text-gray-700 hover:bg-gray-50 transition-colors rounded-t-lg border-b border-gray-100"
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              onEdit();
              setIsEditing(true);
            }}
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
              />
            </svg>
            {t("edit")}
          </button>
          <button
            className="flex w-full items-center gap-2 px-3 py-2 text-sm text-left text-red-600 hover:bg-red-50 transition-colors rounded-b-lg"
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              onDelete();
              setIsDeleting(true);
            }}
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
              />
            </svg>
            {t("delete")}
          </button>
        </>
      )}
    </div>
  );
};

export default PolygonMenu;

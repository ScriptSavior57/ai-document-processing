"use client";

import React, { useRef } from "react";
import { useTranslation } from "react-i18next";

interface PolygonEditButtonsProps {
  isOpen: boolean;
  x: number;
  y: number;
  onSave: () => void;
  onCancel: () => void;
}

export const PolygonEditButtons: React.FC<PolygonEditButtonsProps> = ({
  isOpen,
  x,
  y,
  onSave,
  onCancel,
}) => {
  const { t } = useTranslation("common");
  const buttonsRef = useRef<HTMLDivElement>(null);

  // Prevent clicks from propagating to canvas - REMOVED, causing issues
  // useEffect(() => {
  //   const handleClick = (e: MouseEvent) => {
  //     if (buttonsRef.current?.contains(e.target as Node)) {
  //       e.stopPropagation();
  //     }
  //   };

  //   if (isOpen) {
  //     document.addEventListener("click", handleClick, true);
  //     return () => {
  //       document.removeEventListener("click", handleClick, true);
  //     };
  //   }
  // }, [isOpen]);

  if (!isOpen) {
    console.log("PolygonEditButtons - isOpen is false, not rendering");

    return null;
  }

  console.log("PolygonEditButtons rendering at:", { x, y, isOpen });

  return (
    <div
      ref={buttonsRef}
      className="fixed flex gap-2"
      style={{
        left: `${x}px`,
        top: `${y}px`,
        zIndex: 99999,
        padding: "8px",
        pointerEvents: "auto", // Ensure pointer events work
      }}
    >
      <button
        className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 rounded shadow-md transition-colors cursor-pointer"
        style={{ pointerEvents: "all" }}
        type="button"
        onClick={(e) => {
          console.log("Save button CLICK!", e.target);
          e.preventDefault();
          e.stopPropagation();
          console.log("Calling onSave...");
          try {
            onSave();
            console.log("onSave called successfully");
          } catch (error) {
            console.error("Error calling onSave:", error);
          }
        }}
        onMouseDown={(e) => {
          console.log("Save button MOUSEDOWN!", e.target);
          e.preventDefault();
          e.stopPropagation();
        }}
        onMouseEnter={() => console.log("Mouse on Save button")}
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
      </button>
      <button
        className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 rounded shadow-md border border-gray-300 transition-colors cursor-pointer"
        style={{ pointerEvents: "all" }}
        type="button"
        onClick={(e) => {
          console.log("Cancel button CLICK!", e.target);
          e.preventDefault();
          e.stopPropagation();
          console.log("Calling onCancel...");
          try {
            onCancel();
            console.log("onCancel called successfully");
          } catch (error) {
            console.error("Error calling onCancel:", error);
          }
        }}
        onMouseDown={(e) => {
          console.log("Cancel button MOUSEDOWN!", e.target);
          e.preventDefault();
          e.stopPropagation();
        }}
        onMouseEnter={() => console.log("Mouse on Cancel button")}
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
    </div>
  );
};

export default PolygonEditButtons;

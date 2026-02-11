"use client";

import React from "react";
import { useTranslation } from "react-i18next";

import { ZoomControls } from "./zoom-controls";
import { LegendItemConfig } from "./legend-items";

interface PreviewContainerProps {
  children: React.ReactNode;
  zoom: number;
  zoomMode: "fit" | "zoom";
  legendItems?: LegendItemConfig[];
  className?: string;
  noPadding?: boolean;
}

export const PreviewContainer: React.FC<PreviewContainerProps> = ({
  children,
  zoom,
  zoomMode,
  className = "",
}) => {
  const { t: tCommon } = useTranslation("common");

  return (
    <div className={`bg-background-white p-6 rounded-lg ${className}`}>
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-heading-h5 text-text-black">
          {tCommon("preview")}
        </h3>

        {/* Zoom Controls */}
        <ZoomControls zoom={zoom} zoomMode={zoomMode} />
      </div>

      {/* Preview Content */}
      <div className="border border-border rounded-lg h-[calc(100%-3rem)]">
        {children}
      </div>
    </div>
  );
};

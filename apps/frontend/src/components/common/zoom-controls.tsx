"use client";

import React from "react";
import { useTranslation } from "react-i18next";

interface ZoomControlsProps {
  zoom: number;
  zoomMode: "fit" | "zoom";
  className?: string;
}

export const ZoomControls: React.FC<ZoomControlsProps> = ({
  zoom,
  zoomMode,
  className = "",
}) => {
  const { t: tCommon } = useTranslation("common");

  const getZoomDisplayText = () => {
    if (zoomMode === "fit") {
      return `100% (${tCommon("fit")})`;
    } else {
      return `${Math.round(zoom * 100)}%`;
    }
  };

  const getHintText = () => {
    if (zoomMode === "fit") {
      return tCommon("doubleClickToZoom");
    } else {
      return tCommon("doubleClickToFit");
    }
  };

  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <span className="text-body-s-bold text-text-grey">
        {tCommon("zoom")}:
      </span>
      <span
        className="
        min-w-[80px] 
        text-center 
        text-body-s 
        bg-background-white 
        border border-border 
        px-2 py-1 
        rounded
        text-text-black
      "
      >
        {getZoomDisplayText()}
      </span>
      <div className="text-body-s text-text-grey">{getHintText()}</div>
    </div>
  );
};

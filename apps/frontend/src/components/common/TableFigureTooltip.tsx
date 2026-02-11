"use client";

import React, { useEffect, useState } from "react";
import { Tooltip } from "@heroui/react";

import { downloadService } from "@/lib/services/download-service";

interface TableFigureTooltipProps {
  tableFigureId: string;
  jobId: string;
  tableFigureName?: string;
  children: React.ReactNode;
}

export const TableFigureTooltip: React.FC<TableFigureTooltipProps> = ({
  tableFigureId,
  jobId,
  tableFigureName,
  children,
}) => {
  const [imageSrc, setImageSrc] = useState<string>("");
  const [isHovered, setIsHovered] = useState(false);

  useEffect(() => {
    if (!isHovered || !tableFigureId || !jobId) return;

    const fetchImage = async () => {
      try {
        const thumbnailPath = `${jobId}/extracted/figures/thumbnails/${tableFigureId}.png`;
        const blob = await downloadService.getThumbnailBlob(thumbnailPath);
        const blobUrl = URL.createObjectURL(blob);

        setImageSrc(blobUrl);
      } catch (error) {
        console.error("Failed to load table figure thumbnail:", error);
        setImageSrc("");
      }
    };

    fetchImage();

    return () => {
      if (imageSrc && imageSrc.startsWith("blob:")) {
        URL.revokeObjectURL(imageSrc);
      }
    };
  }, [isHovered, tableFigureId, jobId]);

  return (
    <div
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <Tooltip
        content={
          imageSrc ? (
            <img
              alt={tableFigureName || "Table figure preview"}
              className="max-w-xs max-h-64 object-contain"
              src={imageSrc}
            />
          ) : (
            <span>Loading preview...</span>
          )
        }
        delay={300}
      >
        {children}
      </Tooltip>
    </div>
  );
};

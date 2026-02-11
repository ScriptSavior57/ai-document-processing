"use client";

import React from "react";
import { Stage, Layer, Line } from "react-konva";

interface RoomPolygonViewerProps {
  imageSrc?: string;
  imageWidth: number;
  imageHeight: number;
  points: number[]; // Flat array [x1, y1, x2, y2, ...]
  strokeColor?: string;
  fillColor?: string;
  className?: string;
  maxWidth?: number;
}

/**
 * Simple read-only polygon viewer for displaying room polygons
 * Use this in tables or previews where editing is not needed
 */
export const RoomPolygonViewer: React.FC<RoomPolygonViewerProps> = ({
  imageWidth,
  imageHeight,
  points,
  strokeColor = "#10b981",
  fillColor = "rgba(16, 185, 129, 0.3)",
  className = "",
  maxWidth = 200,
}) => {
  // Calculate container dimensions while maintaining aspect ratio
  const containerWidth = Math.min(imageWidth, maxWidth);
  const containerHeight = (containerWidth / imageWidth) * imageHeight;
  const scale = containerWidth / imageWidth;

  // Scale points for display
  const scaledPoints = points.map((p) => p * scale);

  return (
    <div className={`relative ${className}`}>
      <Stage
        className="border border-gray-200 rounded"
        height={containerHeight}
        width={containerWidth}
      >
        <Layer>
          {/* Polygon */}
          {points.length > 0 && (
            <Line
              closed={points.length > 4}
              fill={fillColor}
              opacity={0.6}
              points={scaledPoints}
              stroke={strokeColor}
              strokeWidth={2}
            />
          )}
        </Layer>
      </Stage>
    </div>
  );
};

export default RoomPolygonViewer;

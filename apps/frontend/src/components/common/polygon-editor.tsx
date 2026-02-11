"use client";

import React, { useState, useRef, useEffect } from "react";
import { Stage, Layer, Line, Circle, Image as KonvaImage } from "react-konva";
import useImage from "use-image";

interface PolygonEditorProps {
  imageSrc: string;
  imageWidth: number;
  imageHeight: number;
  initialPoints?: number[]; // Flat array [x1, y1, x2, y2, ...]
  onPointsChange?: (points: number[]) => void;
  editable?: boolean;
  strokeColor?: string;
  fillColor?: string;
  pointRadius?: number;
  className?: string;
}

interface BackgroundImageProps {
  src: string;
  width: number;
  height: number;
}

const BackgroundImage: React.FC<BackgroundImageProps> = ({
  src,
  width,
  height,
}) => {
  const [image] = useImage(src, "anonymous");

  return <KonvaImage height={height} image={image} width={width} />;
};

export const PolygonEditor: React.FC<PolygonEditorProps> = ({
  imageSrc,
  imageWidth,
  imageHeight,
  initialPoints = [],
  onPointsChange,
  editable = true,
  strokeColor = "blue",
  fillColor = "lightblue",
  pointRadius = 6,
  className = "",
}) => {
  // Convert flat array to 2D array for easier manipulation
  const pointsToArray = (flatPoints: number[]): [number, number][] => {
    const result: [number, number][] = [];

    for (let i = 0; i < flatPoints.length; i += 2) {
      result.push([flatPoints[i], flatPoints[i + 1]]);
    }

    return result;
  };

  // Convert 2D array back to flat array
  const arrayToPoints = (arr: [number, number][]): number[] => {
    return arr.flat();
  };

  const [points, setPoints] = useState<[number, number][]>(
    pointsToArray(initialPoints),
  );
  const [selectedPointIndex, setSelectedPointIndex] = useState<number | null>(
    null,
  );
  const stageRef = useRef<any>(null);
  const isDragging = useRef(false);

  // Update points when initialPoints prop changes
  useEffect(() => {
    setPoints(pointsToArray(initialPoints));
  }, [initialPoints]);

  // Notify parent component when points change
  const notifyPointsChange = (newPoints: [number, number][]) => {
    if (onPointsChange) {
      onPointsChange(arrayToPoints(newPoints));
    }
  };

  const updatePoint = (index: number, x: number, y: number) => {
    if (!editable) return;

    // Constrain points to image boundaries
    const constrainedX = Math.max(0, Math.min(x, imageWidth));
    const constrainedY = Math.max(0, Math.min(y, imageHeight));

    const newPoints = [...points];

    newPoints[index] = [constrainedX, constrainedY];
    setPoints(newPoints);
    notifyPointsChange(newPoints);
  };

  const handleStageClick = (e: any) => {
    if (!editable || isDragging.current) return;

    // Only handle clicks on the stage itself, not on shapes
    if (e.target !== e.target.getStage()) return;

    const stage = e.target.getStage();
    const pointerPos = stage.getPointerPosition();

    if (!pointerPos) return;

    const { x, y } = pointerPos;
    const adjustedX = x / scale;
    const adjustedY = y / scale;

    // If there are no points yet, start creating the polygon
    if (points.length === 0) {
      const newPoints: [number, number][] = [[adjustedX, adjustedY]];

      setPoints(newPoints);
      notifyPointsChange(newPoints);

      return;
    }

    // If there are fewer than 3 points, keep adding points
    if (points.length < 3) {
      const newPoints = [...points, [adjustedX, adjustedY]] as [
        number,
        number,
      ][];

      setPoints(newPoints);
      notifyPointsChange(newPoints);

      return;
    }
  };

  const handleLineClick = (e: any) => {
    if (!editable || isDragging.current) return;

    const stage = e.target.getStage();
    const pointerPos = stage.getPointerPosition();

    if (!pointerPos) return;

    const { x, y } = pointerPos;
    const adjustedX = x / scale;
    const adjustedY = y / scale;

    // Find the nearest line segment to the click
    let insertIndex = 0;
    let minDistance = Infinity;

    for (let i = 0; i < points.length; i++) {
      const nextIndex = (i + 1) % points.length;
      const p1 = points[i];
      const p2 = points[nextIndex];
      const dist = pointToSegmentDistance(
        adjustedX,
        adjustedY,
        p1[0],
        p1[1],
        p2[0],
        p2[1],
      );

      if (dist < minDistance) {
        minDistance = dist;
        insertIndex = nextIndex;
      }
    }

    // Only add point if click is close enough to a line segment (within 10 pixels / scale)
    if (minDistance < 10 / scale) {
      const newPoints = [...points];

      newPoints.splice(insertIndex, 0, [adjustedX, adjustedY]);
      setPoints(newPoints);
      notifyPointsChange(newPoints);
    }
  };

  const handlePointClick = (index: number, e: any) => {
    if (!editable) return;

    e.cancelBubble = true;

    // Double click to remove point (if more than 3 points remain)
    if (e.evt.detail === 2 && points.length > 3) {
      const newPoints = points.filter((_, i) => i !== index);

      setPoints(newPoints);
      notifyPointsChange(newPoints);
      setSelectedPointIndex(null);
    } else {
      setSelectedPointIndex(index);
    }
  };

  const handlePointDragStart = () => {
    isDragging.current = true;
  };

  const handlePointDragEnd = () => {
    // Small delay to prevent click event after drag
    setTimeout(() => {
      isDragging.current = false;
    }, 50);
  };

  const handlePointDragMove = (index: number, e: any) => {
    if (!editable) return;
    const adjustedX = e.target.x() / scale;
    const adjustedY = e.target.y() / scale;

    updatePoint(index, adjustedX, adjustedY);
  };

  // Helper function to find distance from point to line segment
  const pointToSegmentDistance = (
    px: number,
    py: number,
    x1: number,
    y1: number,
    x2: number,
    y2: number,
  ) => {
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

  // Calculate container dimensions while maintaining aspect ratio
  const containerWidth = Math.min(imageWidth, 1200);
  const containerHeight = (containerWidth / imageWidth) * imageHeight;
  const scale = containerWidth / imageWidth;

  return (
    <div className={`relative ${className}`}>
      <Stage
        ref={stageRef}
        className="border border-gray-300 rounded-lg"
        height={containerHeight}
        width={containerWidth}
        onClick={editable ? handleStageClick : undefined}
      >
        <Layer>
          {/* Background Image */}
          {imageSrc && (
            <BackgroundImage
              height={imageHeight * scale}
              src={imageSrc}
              width={imageWidth * scale}
            />
          )}

          {/* Polygon */}
          {points.length > 0 && (
            <Line
              closed={points.length > 2}
              fill={fillColor}
              listening={editable}
              opacity={0.5}
              points={arrayToPoints(points).map((p, i) =>
                i % 2 === 0 ? p * scale : p * scale,
              )}
              stroke={strokeColor}
              strokeWidth={2}
              onClick={editable ? handleLineClick : undefined}
            />
          )}

          {/* Control Points */}
          {editable &&
            points.map(([x, y], i) => (
              <Circle
                key={i}
                draggable
                fill={selectedPointIndex === i ? "orange" : "red"}
                radius={pointRadius}
                stroke="white"
                strokeWidth={2}
                x={x * scale}
                y={y * scale}
                onClick={(e) => handlePointClick(i, e)}
                onDragEnd={handlePointDragEnd}
                onDragMove={(e) => handlePointDragMove(i, e)}
                onDragStart={handlePointDragStart}
                onMouseEnter={(e) => {
                  const container = e.target.getStage()?.container();

                  if (container) {
                    container.style.cursor = "pointer";
                  }
                }}
                onMouseLeave={(e) => {
                  const container = e.target.getStage()?.container();

                  if (container) {
                    container.style.cursor = "default";
                  }
                }}
              />
            ))}
        </Layer>
      </Stage>

      {editable && (
        <div className="mt-4 text-sm text-gray-600 space-y-1">
          {points.length === 0 ? (
            <p className="font-semibold">• Click on the image to add points</p>
          ) : points.length < 3 ? (
            <>
              <p className="font-semibold">
                • Keep clicking to add more points (need at least 3)
              </p>
              <p>• Points: {points.length}</p>
            </>
          ) : (
            <>
              <p>• Drag red points to adjust the polygon</p>
              <p>• Click on the polygon line to add a new point</p>
              <p>• Double-click a point to remove it (minimum 3 points)</p>
              <p>• Points: {points.length}</p>
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default PolygonEditor;

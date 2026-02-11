/**
 * Type definitions for polygon drawing functionality
 */

/**
 * Polygon points represented as a flat array
 * Format: [x1, y1, x2, y2, x3, y3, ...]
 * Example: [100, 100, 300, 100, 250, 250] represents a triangle
 */
export type PolygonPoints = number[];

/**
 * A single point in 2D space
 */
export interface Point {
  x: number;
  y: number;
}

/**
 * Polygon represented as an array of Point objects
 */
export type PolygonPointsArray = Point[];

/**
 * Props for PolygonEditor component
 */
export interface PolygonEditorProps {
  imageSrc: string;
  imageWidth: number;
  imageHeight: number;
  initialPoints?: PolygonPoints;
  onPointsChange?: (points: PolygonPoints) => void;
  editable?: boolean;
  strokeColor?: string;
  fillColor?: string;
  pointRadius?: number;
  className?: string;
}

/**
 * Props for RoomPolygonDrawModal component
 */
export interface RoomPolygonDrawModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (points: PolygonPoints) => Promise<void>;
  imageSrc: string;
  imageWidth: number;
  imageHeight: number;
  initialPoints?: PolygonPoints;
  roomName?: string;
  mode?: "create" | "edit";
}

/**
 * Props for RoomPolygonViewer component
 */
export interface RoomPolygonViewerProps {
  imageSrc?: string;
  imageWidth: number;
  imageHeight: number;
  points: PolygonPoints;
  strokeColor?: string;
  fillColor?: string;
  className?: string;
  maxWidth?: number;
}

/**
 * Room data with polygon information
 */
export interface RoomWithPolygon {
  id: string;
  relationId: string;
  name?: string;
  pointsPt?: PolygonPoints;
  // ... other room fields
}

/**
 * Helper function to convert flat array to Point array
 */
export function pointsToArray(flatPoints: PolygonPoints): PolygonPointsArray {
  const result: PolygonPointsArray = [];

  for (let i = 0; i < flatPoints.length; i += 2) {
    if (i + 1 < flatPoints.length) {
      result.push({ x: flatPoints[i], y: flatPoints[i + 1] });
    }
  }

  return result;
}

/**
 * Helper function to convert Point array to flat array
 */
export function arrayToPoints(points: PolygonPointsArray): PolygonPoints {
  return points.flatMap((p) => [p.x, p.y]);
}

/**
 * Calculate bounding box from polygon points
 */
export function calculateBoundingBox(points: PolygonPoints): {
  minX: number;
  minY: number;
  maxX: number;
  maxY: number;
  width: number;
  height: number;
} {
  if (points.length < 2) {
    return { minX: 0, minY: 0, maxX: 0, maxY: 0, width: 0, height: 0 };
  }

  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;

  for (let i = 0; i < points.length; i += 2) {
    const x = points[i];
    const y = points[i + 1];

    minX = Math.min(minX, x);
    minY = Math.min(minY, y);
    maxX = Math.max(maxX, x);
    maxY = Math.max(maxY, y);
  }

  return {
    minX,
    minY,
    maxX,
    maxY,
    width: maxX - minX,
    height: maxY - minY,
  };
}

/**
 * Check if a point is inside a polygon
 * Uses ray casting algorithm
 */
export function isPointInPolygon(
  point: Point,
  polygonPoints: PolygonPoints,
): boolean {
  const x = point.x;
  const y = point.y;
  let inside = false;

  for (
    let i = 0, j = polygonPoints.length - 2;
    i < polygonPoints.length;
    i += 2
  ) {
    const xi = polygonPoints[i];
    const yi = polygonPoints[i + 1];
    const xj = polygonPoints[j];
    const yj = polygonPoints[j + 1];

    const intersect =
      yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi;

    if (intersect) inside = !inside;

    j = i;
  }

  return inside;
}

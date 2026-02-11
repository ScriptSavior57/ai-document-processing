"""
Shared utilities for converting bounding box formats between bbox_pt and points_pt,
and handling contour data conversion from batch4 output.

This module provides consistent conversion logic used across multiple batch migration scripts.
"""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def convert_bbox_pt_to_points_pt(bbox_pt: Optional[Dict[str, Any]]) -> Optional[List[float]]:
    """
    Convert bbox format {top_left: {x, y}, bottom_right: {x, y}} to points array.

    Args:
        bbox_pt: Bounding box in format {"top_left": {"x": float, "y": float},
                                         "bottom_right": {"x": float, "y": float}}

    Returns:
        Points array [x1, y1, x2, y2, x3, y3, x4, y4] representing rectangle corners in order:
        - top-left
        - top-right
        - bottom-right
        - bottom-left

        Returns None if bbox_pt is None or invalid.
    """
    if not bbox_pt:
        return None

    if not isinstance(bbox_pt, dict):
        logger.warning("bbox_pt is not a dict: %s", type(bbox_pt))
        return None

    required_keys = {"top_left", "bottom_right"}
    if not required_keys.issubset(bbox_pt.keys()):
        logger.warning("bbox_pt missing required keys. Got: %s, need: %s", set(bbox_pt.keys()), required_keys)
        return None

    try:
        tl = bbox_pt["top_left"]
        br = bbox_pt["bottom_right"]

        if not isinstance(tl, dict) or not isinstance(br, dict):
            logger.warning("top_left or bottom_right is not a dict")
            return None

        if "x" not in tl or "y" not in tl or "x" not in br or "y" not in br:
            logger.warning("Missing x or y coordinates in bbox_pt")
            return None

        # Create rectangle points: top-left, top-right, bottom-right, bottom-left
        points_pt = [
            float(tl["x"]), float(tl["y"]),      # top-left
            float(br["x"]), float(tl["y"]),      # top-right
            float(br["x"]), float(br["y"]),      # bottom-right
            float(tl["x"]), float(br["y"])       # bottom-left
        ]

        return points_pt

    except (KeyError, TypeError, ValueError) as e:
        logger.warning("Error converting bbox_pt to points_pt: %s", e)
        return None


def get_or_convert_points_pt(
    bbox_pt: Optional[Dict[str, Any]],
    points_pt: Optional[List[float]],
    legacy_bbox: Optional[Dict[str, Any]] = None,
    relation_name: str = "relation"
) -> Optional[List[float]]:
    """
    Get points_pt field, converting from bbox_pt or legacy bbox if necessary.

    Priority order:
    1. Use existing points_pt if available
    2. Convert from bbox_pt if available
    3. Convert from legacy_bbox if available
    4. Return None

    Args:
        bbox_pt: New bbox format (top_left/bottom_right)
        points_pt: Existing points array
        legacy_bbox: Legacy bbox format (for fallback)
        relation_name: Name for logging context

    Returns:
        Points array or None
    """
    if points_pt:
        return points_pt

    if bbox_pt:
        converted = convert_bbox_pt_to_points_pt(bbox_pt)
        if converted:
            logger.info("Converted bbox_pt to points_pt for %s: %s -> %s", relation_name, bbox_pt, converted)
            return converted

    if legacy_bbox:
        converted = convert_bbox_pt_to_points_pt(legacy_bbox)
        if converted:
            logger.info("Converted legacy bbox to points_pt for %s: %s -> %s", relation_name, legacy_bbox, converted)
            return converted

    return None


def convert_contour_points_to_points_pt(contour_points_pt: Optional[List[Dict[str, float]]]) -> Optional[List[float]]:
    """
    Convert contour points from batch4 format to points_pt array for database storage.

    Args:
        contour_points_pt: List of contour points in format [{"x": float, "y": float}, ...]

    Returns:
        Flattened points array [x1, y1, x2, y2, ...] or None if invalid
    """
    if not contour_points_pt:
        return None

    if not isinstance(contour_points_pt, list):
        logger.warning("contour_points_pt is not a list: %s", type(contour_points_pt))
        return None
    try:
        points_pt = []
        for point in contour_points_pt:
            if not isinstance(point, dict) or "x" not in point or "y" not in point:
                logger.warning("Invalid contour point format: %s", point)
                return None
            points_pt.extend([float(point["x"]), float(point["y"])])

        return points_pt if points_pt else None

    except (TypeError, ValueError) as e:
        logger.warning("Error converting contour_points_pt to points_pt: %s", e)
        return None


def convert_bbox_to_contour_points(bbox_pt: Optional[Dict[str, Any]]) -> Optional[List[float]]:
    """
    Convert bbox to contour points when contour data is not available.
    Creates a rectangular contour from the bounding box.

    Args:
        bbox_pt: Bounding box in format {"top_left": {"x": float, "y": float},
                                         "bottom_right": {"x": float, "y": float}}

    Returns:
        Contour points array [x1, y1, x2, y2, x3, y3, x4, y4] representing rectangle corners
        in clockwise order: top-left, top-right, bottom-right, bottom-left
    """
    # This is the same as convert_bbox_pt_to_points_pt but with clearer naming for contour context
    return convert_bbox_pt_to_points_pt(bbox_pt)


def get_or_convert_contour_points(
    contour_points_pt: Optional[List[Dict[str, float]]],
    bbox_pt: Optional[Dict[str, Any]],
    relation_name: str = "relation"
) -> Optional[List[float]]:
    """
    Get contour points from batch4 output data, converting from bbox if contour is null.

    Priority order:
    1. Use existing contour_points_pt if available and not null
    2. Convert from bbox_pt if contour is null or missing
    3. Return None if neither is available

    Args:
        contour_points_pt: Contour points from batch4 output (may be null)
        bbox_pt: Bounding box from batch4 output
        relation_name: Name for logging context

    Returns:
        Contour points array or None
    """
    # First try to use existing contour points
    if contour_points_pt is not None:
        converted = convert_contour_points_to_points_pt(contour_points_pt)
        if converted:
            logger.info("Using existing contour_points_pt for %s: %d points", relation_name, len(contour_points_pt))
            return converted
        else:
            logger.warning("Failed to convert contour_points_pt for %s, falling back to bbox", relation_name)

    # Fall back to converting bbox to contour
    if bbox_pt:
        converted = convert_bbox_to_contour_points(bbox_pt)
        if converted:
            logger.info("Converted bbox_pt to contour points for %s: %s -> %s", relation_name, bbox_pt, converted)
            return converted
        else:
            logger.warning("Failed to convert bbox_pt to contour points for %s", relation_name)

    logger.warning("No valid contour or bbox data available for %s", relation_name)
    return None

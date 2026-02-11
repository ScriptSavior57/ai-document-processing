"use client";

import React, { useMemo, useState, useEffect } from "react";
import { useTranslation } from "react-i18next";

import { ImagePreview, BoundingBoxItem } from "./image-preview";
import { LegendItemConfig } from "./legend-items";

import {
  TableIconWhite,
  EquipmentIconWhite,
  RoomIconWhite,
} from "@/components/icons";
import { getFirstGenerationId } from "@/utils/job-utils";

interface Bbox {
  topleft: { x: number; y: number };
  bottomright: { x: number; y: number };
}

interface FigureItem {
  id?: string;
  figure?: {
    id: string;
    name?: string;
  } | null;
  bbox?: Bbox | null;
}

interface EquipmentItem {
  id?: string;
  equipmentId?: string;
  equipment?: {
    id: string;
    name?: string;
  } | null;
  bbox?: Bbox | null;
}

interface RoomItem {
  id?: string;
  roomId?: string;
  room?: {
    id: string;
    name?: string;
  } | null;
  bbox?: Bbox | null;
}

interface DrawingImagePreviewProps {
  imageSrc: string;
  backgroundImageSize: { width: number; height: number };
  onImageLoad: (event: React.SyntheticEvent<HTMLImageElement>) => void;
  showFigures: boolean;
  showEquipments: boolean;
  showRooms: boolean;
  onShowFiguresChange: (show: boolean) => void;
  onShowEquipmentsChange: (show: boolean) => void;
  onShowRoomsChange: (show: boolean) => void;
  figureData: FigureItem[];
  equipmentData: EquipmentItem[];
  roomData: RoomItem[];
  jobId: string;
  className?: string;
  isLoading?: boolean;
  // New props for edit/delete functionality
  onBBoxEdit?: (
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
    newBbox: Bbox,
  ) => Promise<void>;
  onBBoxDelete?: (
    relationId: string,
    type: "figure" | "equipment" | "room" | "floor",
  ) => Promise<void>;
  enableBBoxEditing?: boolean;
  // Highlight functionality
  highlightRelationIds: string[];
}

export const DrawingImagePreview: React.FC<DrawingImagePreviewProps> = ({
  imageSrc,
  backgroundImageSize,
  onImageLoad,
  showFigures,
  showEquipments,
  showRooms,
  onShowFiguresChange,
  onShowEquipmentsChange,
  onShowRoomsChange,
  figureData,
  equipmentData,
  roomData,
  jobId,
  className = "",
  isLoading = false,
  onBBoxEdit,
  onBBoxDelete,
  enableBBoxEditing = false,
  highlightRelationIds = [],
}) => {
  const { t: tCommon } = useTranslation("common");
  const [firstGenerationId, setFirstGenerationId] = useState<string | null>(
    null,
  );

  useEffect(() => {
    let mounted = true;

    const fetchGen = async () => {
      try {
        const genId = await getFirstGenerationId(jobId);

        if (mounted) setFirstGenerationId(genId);
      } catch {
        if (mounted) setFirstGenerationId(null);
      }
    };

    if (jobId) fetchGen();

    return () => {
      mounted = false;
    };
  }, [jobId]);

  // Transform data to BoundingBoxItem format
  const boundingBoxItems = useMemo((): BoundingBoxItem[] => {
    const items: BoundingBoxItem[] = [];

    // Add figure items
    figureData.forEach((relation) => {
      if (relation.figure && relation.bbox && relation.id) {
        const isHighlighted = highlightRelationIds.includes(relation.id);

        items.push({
          id: relation.figure.id,
          relationId: relation.id, // Add relation ID for editing
          name: relation.figure.name,
          bbox: relation.bbox,
          color: "#3b82f6",
          link: firstGenerationId
            ? `/jobs/${jobId}/generations/${firstGenerationId}/table-figure/${relation.figure.id}`
            : undefined,
          visible: showFigures,
          type: "figure",
          editable: enableBBoxEditing,
          isHighlighted,
        });
      }
    });

    // Add equipment items
    equipmentData.forEach((relation) => {
      if (relation.equipment && relation.bbox && relation.id) {
        const isHighlighted = highlightRelationIds.includes(relation.id);

        items.push({
          id: relation.equipment.id,
          relationId: relation.id, // Add relation ID for editing
          name: relation.equipment.name,
          bbox: relation.bbox,
          color: "#8b5cf6",
          link: firstGenerationId
            ? `/jobs/${jobId}/generations/${firstGenerationId}/equipments/${relation.equipment.id}`
            : undefined,
          visible: showEquipments,
          type: "equipment",
          editable: enableBBoxEditing,
          isHighlighted,
        });
      }
    });

    // Add room items
    roomData.forEach((relation) => {
      if (relation.room && relation.bbox && relation.id) {
        const isHighlighted = highlightRelationIds.includes(relation.id);

        items.push({
          id: relation.room.id,
          relationId: relation.id, // Add relation ID for editing
          name: relation.room.name,
          bbox: relation.bbox,
          color: "#10b981", // Always green - animation will handle highlighting
          link: firstGenerationId
            ? `/jobs/${jobId}/generations/${firstGenerationId}/room/${relation.room.id}`
            : undefined,
          visible: showRooms,
          type: "room",
          editable: enableBBoxEditing,
          isHighlighted,
        });
      }
    });

    return items;
  }, [
    figureData,
    equipmentData,
    roomData,
    jobId,
    showFigures,
    showEquipments,
    showRooms,
    enableBBoxEditing,
    highlightRelationIds,
  ]);

  // Create legend items
  const legendItems = useMemo(
    (): LegendItemConfig[] => [
      {
        key: "figures",
        label: tCommon("figure"),
        icon: <TableIconWhite size={24} />,
        color: "#3b82f6",
        checked: showFigures,
        onChange: onShowFiguresChange,
      },
      {
        key: "equipments",
        label: tCommon("equipment"),
        icon: <EquipmentIconWhite size={24} />,
        color: "#8b5cf6",
        checked: showEquipments,
        onChange: onShowEquipmentsChange,
      },
      {
        key: "rooms",
        label: tCommon("room"),
        icon: <RoomIconWhite size={24} />,
        color: "#10b981",
        checked: showRooms,
        onChange: onShowRoomsChange,
      },
    ],
    [
      tCommon,
      showFigures,
      showEquipments,
      showRooms,
      onShowFiguresChange,
      onShowEquipmentsChange,
      onShowRoomsChange,
    ],
  );

  return (
    <ImagePreview
      altText="Drawing preview"
      backgroundImageSize={backgroundImageSize}
      boundingBoxItems={boundingBoxItems}
      className={className}
      imageSrc={imageSrc}
      isLoading={isLoading}
      legendItems={legendItems}
      onBBoxDelete={onBBoxDelete}
      onBBoxEdit={onBBoxEdit}
      onImageLoad={onImageLoad}
    />
  );
};

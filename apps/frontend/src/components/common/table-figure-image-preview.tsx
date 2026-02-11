"use client";

import React, { useMemo, useState, useEffect } from "react";
import { useTranslation } from "react-i18next";

import { ImagePreview, BoundingBoxItem } from "./image-preview";
import { LegendItemConfig } from "./legend-items";

import { EquipmentIconWhite } from "@/components/icons";
import { getFirstGenerationId } from "@/utils/job-utils";

interface Bbox {
  topleft: { x: number; y: number };
  bottomright: { x: number; y: number };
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

interface FigureImagePreviewProps {
  imageSrc: string;
  backgroundImageSize: { width: number; height: number };
  onImageLoad: (event: React.SyntheticEvent<HTMLImageElement>) => void;
  showEquipments: boolean;
  onShowEquipmentsChange: (show: boolean) => void;
  equipmentData: EquipmentItem[];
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
}

export const FigureImagePreview: React.FC<FigureImagePreviewProps> = ({
  imageSrc,
  backgroundImageSize,
  onImageLoad,
  showEquipments,
  onShowEquipmentsChange,
  equipmentData,
  jobId,
  className = "",
  isLoading = false,
  onBBoxEdit,
  onBBoxDelete,
  enableBBoxEditing = false,
}) => {
  const { t: tCommon } = useTranslation("common");

  // Transform data to BoundingBoxItem format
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

  const boundingBoxItems = useMemo((): BoundingBoxItem[] => {
    const items: BoundingBoxItem[] = [];

    // Add equipment items
    equipmentData.forEach((relation) => {
      if (relation.equipment && relation.bbox) {
        items.push({
          id: relation.equipment.id,
          relationId: relation.id, // Add relation ID for editing
          name: relation.equipment.name,
          bbox: relation.bbox,
          color: "#8b5cf6",
          link: enableBBoxEditing
            ? undefined
            : firstGenerationId
              ? `/jobs/${jobId}/generations/${firstGenerationId}/equipments/${relation.equipment.id}`
              : undefined,
          visible: showEquipments,
          type: "equipment",
          editable: enableBBoxEditing,
        });
      }
    });

    return items;
  }, [equipmentData, jobId, showEquipments, enableBBoxEditing]);

  // Create legend items
  const legendItems = useMemo(
    (): LegendItemConfig[] => [
      {
        key: "equipments",
        label: tCommon("equipment"),
        icon: <EquipmentIconWhite size={24} />,
        color: "#8b5cf6",
        checked: showEquipments,
        onChange: onShowEquipmentsChange,
      },
    ],
    [tCommon, showEquipments, onShowEquipmentsChange],
  );

  return (
    <ImagePreview
      altText="Figure preview"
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

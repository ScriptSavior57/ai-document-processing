"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { equipmentRelationService } from "@/lib/services/equipment-relation-service";
import {
  DrawingEquipmentPaginatedResponseType,
  DrawingEquipmentExpandResponseType,
} from "@/types/relation-types";

type EquipmentByDrawingTableProps = {
  drawingId?: string;
  generationId?: string;
  equipmentNameFilter?: string;
};

export default function EquipmentsByDrawingTable({
  drawingId,
  generationId,
  equipmentNameFilter,
}: EquipmentByDrawingTableProps) {
  const { t: tCommon } = useTranslation("common");
  const [data, setData] = useState<DrawingEquipmentPaginatedResponseType>({
    items: [],
    meta: { totalPages: 0, page: 1, countPerPage: 10, totalCount: 0 },
  });
  const [loading, setLoading] = useState(false);

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "15%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "drawingName",
      label: tCommon("drawingName"),
      width: "20%",
      renderCell: (item: any) => item.drawing?.name || "—",
    },
    {
      key: "equipmentName",
      label: tCommon("equipmentName"),
      width: "25%",
      renderCell: (item: any) => {
        const equipmentName = item.equipment?.name || "—";
        const isDummy = equipmentName?.toLowerCase().includes("dummy");

        return item.equipment?.id ? (
          <Link
            className={`underline ${
              isDummy ? "text-gray-500 italic" : "text-main-primary"
            }`}
            href={`/jobs/${item.equipment?.jobId}/generations/${generationId}/equipments/${item.equipment.id}`}
          >
            {equipmentName}
          </Link>
        ) : (
          <span className={isDummy ? "text-gray-500 italic" : ""}>
            {equipmentName}
          </span>
        );
      },
    },
    {
      key: "boundaryPoints",
      label: tCommon("boundaryPoints"),
      width: "40%",
      renderCell: (item: any) => {
        // First try pointsPt array, then fall back to bboxRelative for backward compatibility
        if (
          item.pointsPt &&
          Array.isArray(item.pointsPt) &&
          item.pointsPt.length >= 2
        ) {
          // Convert flat array [x1, y1, x2, y2, ...] to coordinate pairs
          const points = [];

          for (let i = 0; i < item.pointsPt.length; i += 2) {
            if (i + 1 < item.pointsPt.length) {
              points.push(
                `(${item.pointsPt[i].toFixed(2)}, ${item.pointsPt[i + 1].toFixed(2)})`,
              );
            }
          }

          return (
            <div className="bg-background-white-secondary border border-main-disabled rounded-md p-2 text-xs font-mono">
              <div className="flex flex-wrap gap-1">
                {points.slice(0, 4).map((point, index) => (
                  <span key={index} className="text-text-black">
                    {point}
                  </span>
                ))}
                {points.length > 4 && (
                  <span className="text-text-grey">
                    +{points.length - 4} more
                  </span>
                )}
              </div>
            </div>
          );
        }

        return <span className="text-text-disabled text-xs">N/A</span>;
      },
    },
  ];

  const loadData = () => {
    if (!drawingId) return;

    setLoading(true);
    const params = {
      drawingId,
      equipmentName: equipmentNameFilter,
      expand: true,
      fetchAll: true,
    };

    equipmentRelationService
      .getDrawingEquipments(params)
      .then((res) => {
        setData(res);
        console.log("Drawing Equipments", res);
      })
      .catch((err) => {
        console.error("Failed to load drawing-equipment data", err);
        setData({
          items: [],
          meta: { totalPages: 0, page: 1, countPerPage: 10, totalCount: 0 },
        });
      })
      .finally(() => {
        setLoading(false);
      });
  };

  useEffect(() => {
    loadData();
  }, [drawingId, equipmentNameFilter]);

  if (loading) {
    return (
      <div className="flex justify-center items-center py-8">
        <div className="flex flex-col items-center space-y-4">
          <LoadingIndicator size="lg" />
          <div className="text-gray-500">{tCommon("loading")}</div>
        </div>
      </div>
    );
  }

  type TableItem = DrawingEquipmentExpandResponseType & { id: string };

  const filteredItems = equipmentNameFilter
    ? data.items.filter((item: any) =>
        item.equipment?.name
          ?.toLowerCase()
          .includes(equipmentNameFilter.toLowerCase()),
      )
    : data.items;

  return <CustomTable columns={columns} items={filteredItems as TableItem[]} />;
}

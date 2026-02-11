"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { EquipmentTableFigurePaginatedResponseType } from "@/types/relation-types";
import { equipmentRelationService } from "@/lib/services/equipment-relation-service";

type EquipmentFigureTableProps = {
  equipmentId?: string;
  generationId?: string;
};

export default function EquipmentFigureTable(props: EquipmentFigureTableProps) {
  const { t: tCommon } = useTranslation("common");
  const { t } = useTranslation("equipments");
  const [data, setData] = useState<EquipmentTableFigurePaginatedResponseType>({
    items: [],
    meta: { page: 1, countPerPage: 10, totalPages: 0, totalCount: 0 },
  });
  const [loading, setLoading] = useState(false);

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "25%",
      renderCell: (item: any) => <IdWithTooltip id={item.figure?.id || ""} />,
    },
    {
      key: "equipmentName",
      label: tCommon("equipmentName"),
      width: "25%",
      renderCell: (item: any) => {
        const equipmentName = item.equipment?.name || "";
        const isDummy = equipmentName?.toLowerCase().includes("dummy");

        return (
          <span className={isDummy ? "text-gray-500 italic" : ""}>
            {equipmentName}
          </span>
        );
      },
    },
    {
      key: "tableFigureName",
      label: t("tableFigureName"),
      width: "25%",
      renderCell: (item: any) =>
        item.figure?.id ? (
          <Link
            className="text-main-primary underline"
            href={`/jobs/${item.figure?.jobId}/generations/${props.generationId}/table-figure/${item.figure.id}`}
          >
            {item.figure.name || "—"}
          </Link>
        ) : (
          item.figure?.name || "—"
        ),
    },
    {
      key: "boundaryPoints",
      label: tCommon("boundaryPoints"),
      width: "25%",
      renderCell: (item: any) => {
        if (
          item.pointsPt &&
          Array.isArray(item.pointsPt) &&
          item.pointsPt.length >= 2
        ) {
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
    if (!props.equipmentId) return;

    setLoading(true);
    const params = {
      equipmentId: props.equipmentId,
      expand: true,
      fetchAll: true,
    };

    equipmentRelationService
      .getEquipmentFigures(params)
      .then((res) => {
        setData(res);
      })
      .catch((err) => {
        console.error("Failed to load equipment-figure data", err);
        setData({
          items: [],
          meta: { page: 1, countPerPage: 10, totalPages: 0, totalCount: 0 },
        });
      })
      .finally(() => {
        setLoading(false);
      });
  };

  useEffect(() => {
    loadData();
  }, [props.equipmentId]);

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

  const transformedItems = data.items.map((item, index) => ({
    ...item,
    id: item.id || `equipment-figure-${index}`,
  }));

  return <CustomTable columns={columns} items={transformedItems} />;
}

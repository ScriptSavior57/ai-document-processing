"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { DrawingEquipmentPaginatedResponseType } from "@/types/relation-types";
import { getFirstGenerationId } from "@/utils/job-utils";
import { equipmentRelationService } from "@/lib/services/equipment-relation-service";

type EquipmentDrawingTableProps = {
  equipmentId?: string;
  generationId?: string;
};

export default function EquipmentDrawingTable(
  props: EquipmentDrawingTableProps,
) {
  const { t: tCommon } = useTranslation("common");
  const [data, setData] = useState<DrawingEquipmentPaginatedResponseType>({
    items: [],
    meta: { totalPages: 0, page: 1, countPerPage: 10, totalCount: 0 },
  });
  const [loading, setLoading] = useState(false);
  const [firstGenerationByJob, setFirstGenerationByJob] = useState<
    Record<string, string | null>
  >({});

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "25%",
      renderCell: (item: any) => <IdWithTooltip id={item.drawing?.id || ""} />,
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
      key: "drawingName",
      label: tCommon("drawingName"),
      width: "25%",
      renderCell: (item: any) => {
        // Prefer jobId from the drawing, but fall back to equipment.jobId if missing
        const jobId = item.drawing?.jobId || item.equipment?.jobId;

        if (!item.drawing?.id) {
          return item.drawing?.name || "—";
        }

        // Build path conditionally: include generation segment only when provided
        const genId = props.generationId || firstGenerationByJob[jobId];
        const generationSegment = genId ? `/generations/${genId}` : "";

        const basePath = jobId
          ? `/jobs/${jobId}${generationSegment}/drawing/${item.drawing.id}?highlightIds=${item.id}`
          : `/drawing/${item.drawing.id}?highlightIds=${item.id}`;

        return (
          <Link className="text-main-primary underline" href={basePath}>
            {item.drawing?.name || "—"}
          </Link>
        );
      },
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
      .getDrawingEquipments(params)
      .then((res) => {
        setData(res);
      })
      .catch((err) => {
        console.error("Failed to load equipment-drawing data", err);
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
  }, [props.equipmentId]);

  useEffect(() => {
    const jobIds = Array.from(
      new Set(
        data.items
          .map((it: any) => it.drawing?.jobId || it.equipment?.jobId)
          .filter(Boolean),
      ),
    );

    if (jobIds.length === 0) return;

    const fetchGenerations = async () => {
      const map: Record<string, string | null> = {};

      await Promise.all(
        jobIds.map(async (jid) => (map[jid] = await getFirstGenerationId(jid))),
      );
      setFirstGenerationByJob(map);
    };

    fetchGenerations();
  }, [data.items]);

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

  const transformedItems = data.items.map((item: any, index: number) => ({
    ...item,
    id: item.id || `equipment-drawing-${index}`,
  }));

  return <CustomTable columns={columns} items={transformedItems} />;
}

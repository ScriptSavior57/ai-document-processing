"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { drawingFigureApi } from "@/lib/services/drawing-figure-service";
import { DrawingFigurePaginatedResponseType } from "@/types/relation-types";

type DrawingFigureTableProps = {
  drawingId?: string;
  generationId?: string;
  jobId?: string;
  tableFigureNameFilter?: string;
};

export default function TableFiguresByDrawingTable(
  props: DrawingFigureTableProps,
) {
  const { t: tCommon } = useTranslation("common");
  const { t } = useTranslation("figures");
  const [data, setData] = useState<DrawingFigurePaginatedResponseType>({
    items: [],
    meta: { page: 1, countPerPage: 10, totalPages: 0, totalCount: 0 },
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
      renderCell: (item: any) => item.drawing?.name || "",
    },
    {
      key: "tableFigureName",
      label: t("tableFigureName"),
      width: "20%",
      renderCell: (item: any) =>
        item.tableFigure?.id ? (
          <Link
            className="text-main-primary underline"
            href={`/jobs/${props.jobId}/generations/${props.generationId}/table-figure/${item.tableFigure.id}`}
          >
            {item.tableFigure?.name || "—"}
          </Link>
        ) : (
          item.tableFigure?.name || "—"
        ),
    },
    {
      key: "boundaryPoints",
      label: tCommon("boundaryPoints"),
      width: "45%",
      renderCell: (item: any) => {
        // First try pointsPt array, then fall back to bboxPt for backward compatibility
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
                {points.slice(0, 6).map((point, index) => (
                  <span key={index} className="text-text-black">
                    {point}
                  </span>
                ))}
                {points.length > 6 && (
                  <span className="text-text-grey">
                    +{points.length - 6} more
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
    setLoading(true);
    drawingFigureApi
      .getDrawingFigure({
        drawingId: props.drawingId,
        tableFigureName: props.tableFigureNameFilter,
        fetchAll: true,
        expand: true,
      })
      .then((res) => {
        setData(res);
        console.log("Drawing-Figure: ", res);
      })
      .catch((err) => {
        console.error("Failed to load drawing-figure data", err);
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
  }, [props.drawingId, props.tableFigureNameFilter]);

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

  return <CustomTable columns={columns} items={data.items} />;
}

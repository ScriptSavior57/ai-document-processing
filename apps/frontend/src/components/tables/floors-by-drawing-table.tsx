"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { drawingFloorApi } from "@/lib/services/drawing-floor-service";
import { DrawingFloorPaginatedResponseType } from "@/types/relation-types";

type DrawingFloorTableProps = {
  drawingId?: string;
  generationId?: string;
};

export default function FloorsByDrawingTable(props: DrawingFloorTableProps) {
  const { t: tCommon } = useTranslation("common");
  const [data, setData] = useState<DrawingFloorPaginatedResponseType>({
    items: [],
    meta: { page: 1, countPerPage: 10, totalPages: 0, totalCount: 0 },
  });
  const [loading, setLoading] = useState(false);

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "25%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "drawingName",
      label: tCommon("drawingName"),
      width: "35%",
      renderCell: (item: any) => item.drawing?.name || "—",
    },
    {
      key: "floorName",
      label: tCommon("floorName"),
      width: "40%",
      renderCell: (item: any) =>
        item.floor?.id ? (
          <Link
            className="text-main-primary underline"
            href={`/jobs/${item.floor.jobId}/generations/${props.generationId}/floor/${item.floor.id}`}
          >
            {item.floor?.name || "—"}
          </Link>
        ) : (
          item.floor?.name || "—"
        ),
    },
  ];

  const loadData = () => {
    setLoading(true);
    drawingFloorApi
      .getDrawingFloor({
        drawingId: props.drawingId,
        fetchAll: true,
        expand: true,
      })
      .then((res) => {
        setData(res);
        console.log("Drawing-Floor: ", res);
      })
      .catch((err) => {
        console.error("Failed to load drawing-floor data", err);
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
  }, [props.drawingId]);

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

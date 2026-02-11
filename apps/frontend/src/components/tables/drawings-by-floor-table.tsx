"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { drawingFloorApi } from "@/lib/services/drawing-floor-service";
import { getFirstGenerationId } from "@/utils/job-utils";
import { DrawingFloorPaginatedResponseType } from "@/types/relation-types";

type DrawingsByFloorTableProps = {
  drawingId?: string;
  floorId?: string;
  jobId?: string;
  generationId?: string;
};

export default function DrawingsByFloorTable(props: DrawingsByFloorTableProps) {
  const { t: tCommon } = useTranslation("common");
  const { t } = useTranslation("floors");
  const [data, setData] = useState<DrawingFloorPaginatedResponseType>({
    items: [],
    meta: { page: 1, countPerPage: 10, totalPages: 0, totalCount: 0 },
  });
  const [loading, setLoading] = useState(false);
  const [firstGenerationByJob, setFirstGenerationByJob] = useState<
    Record<string, string | null>
  >({});

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "20%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "floorName",
      label: t("floorName"),
      width: "20%",
      renderCell: (item: any) => item.floor?.name || "",
    },
    {
      key: "drawingName",
      label: tCommon("drawingName"),
      width: "20%",
      renderCell: (item: any) =>
        item.drawing?.id
          ? (() => {
              const genId =
                props.generationId || firstGenerationByJob[item.drawing?.jobId];

              if (!genId) return <span>{item.drawing?.name || "—"}</span>;

              const href = `/jobs/${item.drawing?.jobId}/generations/${genId}/drawing/${item.drawing.id}?highlightIds=${item.id}`;

              return (
                <Link className="text-main-primary underline" href={href}>
                  {item.drawing?.name || "—"}
                </Link>
              );
            })()
          : item.drawing?.name || "—",
    },
  ];

  const loadData = () => {
    setLoading(true);
    drawingFloorApi
      .getDrawingFloor({
        drawingId: props.drawingId,
        floorId: props.floorId,
        expand: true,
        fetchAll: true,
      })
      .then((res) => {
        setData(res);
        console.log("Drawing-Floor : ", res);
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
  }, [props.floorId, props.drawingId]);

  useEffect(() => {
    const jobIds = Array.from(
      new Set(
        data.items
          .map((item: any) => item.drawing?.jobId)
          .filter((v: any) => v),
      ),
    );

    if (jobIds.length === 0) return;

    const fetchGenerations = async () => {
      const map: Record<string, string | null> = {};

      await Promise.all(
        jobIds.map(async (jid) => {
          map[jid] = await getFirstGenerationId(jid);
        }),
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

  return <CustomTable columns={columns} items={data.items} />;
}

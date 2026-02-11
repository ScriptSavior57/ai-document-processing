"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { drawingRoomApi } from "@/lib/services/drawing-room-service";
import { getFirstGenerationId } from "@/utils/job-utils";
import { DrawingRoomPaginatedResponseType } from "@/types/relation-types";

type DrawingRoomTableProps = {
  drawingId?: string;
  generationId?: string;
  refreshTrigger?: number;
  roomNameFilter?: string;
};

export default function RoomsByDrawingTable(props: DrawingRoomTableProps) {
  const { t: tCommon } = useTranslation("common");
  const [data, setData] = useState<DrawingRoomPaginatedResponseType>({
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
      width: "20%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "drawingName",
      label: tCommon("drawingName"),
      width: "25%",
      renderCell: (item: any) => {
        const jobId = item.drawing?.jobId;

        if (!item.drawing?.id || !jobId) {
          return item.drawing?.name || "";
        }

        const genId = props.generationId ?? firstGenerationByJob[jobId];
        const generationSegment = genId ? `/generations/${genId}` : "";

        if (!genId) {
          return <span>{item.drawing?.name || ""}</span>;
        }

        const href = `/jobs/${jobId}${generationSegment}/drawing/${item.drawing.id}?highlightIds=${item.id}`;

        return (
          <Link className="text-main-primary underline" href={href}>
            {item.drawing?.name || ""}
          </Link>
        );
      },
    },
    {
      key: "roomName",
      label: tCommon("roomName"),
      width: "25%",
      renderCell: (item: any) => {
        const roomName = item.room?.name || "—";
        const isEmpty = roomName?.toLowerCase().includes("empty");

        if (isEmpty || !item.room?.id) {
          return <span className="text-gray-500 italic">{roomName}</span>;
        }

        return (
          <Link
            className="text-main-primary underline"
            href={`/jobs/${item.room.jobId}/generations/${props.generationId}/room/${item.room.id}`}
          >
            {roomName}
          </Link>
        );
      },
    },
    {
      key: "boundaryPoints",
      label: tCommon("boundaryPoints"),
      width: "30%",
      renderCell: (item: any) => {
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
    setLoading(true);
    drawingRoomApi
      .getDrawingRoom({
        drawingId: props.drawingId,
        roomName: props.roomNameFilter,
        fetchAll: true,
        expand: true,
      })
      .then((res) => {
        setData(res);
        console.log("Drawing-Room: ", res);
      })
      .catch((err) => {
        console.error("Failed to load drawing-room data", err);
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
  }, [props.drawingId, props.refreshTrigger, props.roomNameFilter]);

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

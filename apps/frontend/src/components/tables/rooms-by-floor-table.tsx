"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { floorRoomApi } from "@/lib/services/floor-room-service";

type RoomsByFloorTableProps = {
  floorId?: string;
  roomId?: string;
  generationId?: string;
};

export default function RoomsByFloorTable(props: RoomsByFloorTableProps) {
  const { t: tCommon } = useTranslation("common");
  const { t } = useTranslation("floors");
  const [data, setData] = useState({ items: [], meta: { totalPages: 0 } });
  const [loading, setLoading] = useState(false);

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
      key: "roomName",
      label: tCommon("roomName"),
      width: "20%",
      renderCell: (item: any) => {
        const roomName = item.room?.name || "";
        const isEmpty = roomName?.toLowerCase().includes("empty");

        if (isEmpty || !item.room?.id) {
          return <span className="text-gray-500 italic">{roomName}</span>;
        }

        return (
          <Link
            className="text-main-primary underline"
            href={`/jobs/${item.room?.jobId}/generations/${props.generationId}/room/${item.room?.id}`}
          >
            {roomName}
          </Link>
        );
      },
    },
  ];

  const loadData = () => {
    setLoading(true);
    const params = {
      floorId: props.floorId,
      roomId: props.roomId,
      expand: true,
      fetchAll: true,
    };

    floorRoomApi
      .getFloorRoom(params)
      .then((res) => {
        setData(res);
        console.log("Floor-Room : ", res);
      })
      .catch((err) => {
        console.error("Failed to load floor-room data", err);
        setData({ items: [], meta: { totalPages: 0 } });
      })
      .finally(() => {
        setLoading(false);
      });
  };

  useEffect(() => {
    loadData();
  }, [props.floorId, props.roomId]);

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

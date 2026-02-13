"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { floorRoomApi } from "@/lib/services/floor-room-service";

type FloorsByRoomTableProps = {
  roomId?: string | any;
  generationId?: string;
};

export default function FloorsByRoomTable(props: FloorsByRoomTableProps) {
  const { t: tCommon } = useTranslation("common");
  const { t } = useTranslation("rooms");
  const [data, setData] = useState({ items: [], meta: { totalPages: 0 } });
  const [loading, setLoading] = useState(false);

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "33.33%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "roomName",
      label: t("roomName"),
      width: "33.33%",
      renderCell: (item: any) => {
        const roomName = item.room?.name || "";
        const isDummy = roomName?.toLowerCase().includes("empty");

        return (
          <span className={isDummy ? "text-gray-500 italic" : ""}>
            {roomName}
          </span>
        );
      },
    },
    {
      key: "floorName",
      label: t("floorName"),
      width: "33.33%",
      renderCell: (item: any) => (
        <Link
          className="text-main-primary underline"
          href={`/jobs/${item.floor?.jobId}/generations/${props.generationId}/floor/${item.floor?.id}`}
        >
          {item.floor?.name || ""}
        </Link>
      ),
    },
    // TODO: Bounding box column removed - uncomment below if needed in the future
    // {
    //   key: "bbox",
    //   label: tCommon("bbox"),
    //   width: "25%",
    //   renderCell: (item: any) =>
    //     item.bbox ? (
    //       <div className="bg-background-white-secondary border border-main-disabled rounded-md p-2 text-xs font-mono">
    //         <div className="flex flex-col space-y-1">
    //           <div className="flex items-center space-x-2">
    //             <span className="text-main-primary font-semibold">TL:</span>
    //             <span className="text-text-black">
    //               ({item.bbox.top_left?.x || 0}, {item.bbox.top_left?.y || 0})
    //             </span>
    //           </div>
    //           <div className="flex items-center space-x-2">
    //             <span className="text-danger font-semibold">BR:</span>
    //             <span className="text-text-black">
    //               ({item.bbox.bottom_right?.x || 0},{" "}
    //               {item.bbox.bottom_right?.y || 0})
    //             </span>
    //           </div>
    //         </div>
    //       </div>
    //     ) : (
    //       <span className="text-text-disabled text-xs">N/A</span>
    //     ),
    // },
  ];

  const loadData = () => {
    setLoading(true);
    const params = {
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
  }, [props.roomId]);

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

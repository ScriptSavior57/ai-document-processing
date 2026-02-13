"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { equipmentRoomApi } from "@/lib/services/equipment-room-service";

type EquipmentsByRoomTableProps = {
  roomId?: string;
  generationId?: string;
};

export default function EquipmentsByRoomTable(
  props: EquipmentsByRoomTableProps,
) {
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
      key: "equipmentName",
      label: tCommon("equipmentName"),
      width: "33.33%",
      renderCell: (item: any) => {
        const equipmentName = item.equipment?.name || "—";
        const isDummy = equipmentName?.toLowerCase().includes("dummy");

        return item.equipment?.id ? (
          <Link
            className={`underline ${
              isDummy ? "text-gray-500 italic" : "text-main-primary"
            }`}
            href={`/jobs/${item.equipment?.jobId}/generations/${props.generationId}/equipments/${item.equipment.id}`}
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

    equipmentRoomApi
      .getEquipmentRoom(params)
      .then((res) => {
        setData(res);
        console.log("Equipment-Room : ", res);
      })
      .catch((err) => {
        console.error("Failed to load equipment-room data", err);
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

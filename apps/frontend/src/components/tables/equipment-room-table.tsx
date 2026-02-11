"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { EquipmentRoomPaginatedResponseType } from "@/types/relation-types";
import { equipmentRelationService } from "@/lib/services/equipment-relation-service";

type EquipmentRoomTableProps = {
  equipmentId?: string;
  generationId?: string;
};

export default function EquipmentRoomTable(props: EquipmentRoomTableProps) {
  const { t: tCommon } = useTranslation("common");
  const { t } = useTranslation("equipments");
  const [data, setData] = useState<EquipmentRoomPaginatedResponseType>({
    items: [],
    meta: { page: 1, countPerPage: 10, totalPages: 0, totalCount: 0 },
  });
  const [loading, setLoading] = useState(false);

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "25%",
      renderCell: (item: any) => <IdWithTooltip id={item.room?.id || ""} />,
    },
    {
      key: "equipmentName",
      label: t("equipmentName"),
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
      key: "roomName",
      label: t("roomName"),
      width: "50%",
      renderCell: (item: any) => {
        const roomName = item.room?.name || "—";
        const isEmpty = roomName?.toLowerCase().includes("empty");

        if (isEmpty || !item.room?.id) {
          return <span className="text-gray-500 italic">{roomName}</span>;
        }

        return (
          <Link
            className="text-main-primary underline"
            href={`/jobs/${item.room?.jobId}/generations/${props.generationId}/room/${item.room.id}`}
          >
            {roomName}
          </Link>
        );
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
      .getEquipmentRooms(params)
      .then((res) => {
        setData(res);
      })
      .catch((err) => {
        console.error("Failed to load equipment-room data", err);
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
    id: item.id || `equipment-room-${index}`,
  }));

  return <CustomTable columns={columns} items={transformedItems} />;
}

"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { tableFigureRelationService } from "@/lib/services/table-figure-relation-service";
import { EquipmentTableFigurePaginatedResponseType } from "@/types/relation-types";

type FigureEquipmentTableProps = {
  tableFigureId?: string;
  generationId?: string;
};

export default function TableFigureEquipmentTable(
  props: FigureEquipmentTableProps,
) {
  const { t } = useTranslation("figures");
  const { t: tCommon } = useTranslation("common");
  const [data, setData] = useState<EquipmentTableFigurePaginatedResponseType>({
    items: [],
    meta: { totalPages: 0, page: 1, countPerPage: 10, totalCount: 0 },
  });
  const [loading, setLoading] = useState(false);

  const columns = [
    {
      key: "id",
      label: tCommon("id"),
      width: "33%",
      renderCell: (item: any) => <IdWithTooltip id={item.id} />,
    },
    {
      key: "tableFigureName",
      label: t("tableFigureName"),
      width: "33%",
      renderCell: (item: any) => item.figure?.name || "",
    },
    {
      key: "equipmentName",
      label: tCommon("equipmentName"),
      width: "34%",
      renderCell: (item: any) =>
        item.equipment?.id ? (
          <Link
            className="text-main-primary underline"
            href={`/jobs/${item.equipment.jobId}/generations/${props.generationId}/equipments/${item.equipment.id}`}
          >
            {item.equipment.name || "—"}
          </Link>
        ) : (
          item.equipment?.name || "—"
        ),
    },
  ];

  const loadData = () => {
    setLoading(true);
    const params = {
      figureId: props.tableFigureId,
      expand: true,
      fetchAll: true,
    };

    tableFigureRelationService
      .getFigureEquipments(params)
      .then((res) => {
        setData(res);
        console.log("Figure-Equipment: ", res);
      })
      .catch((err) => {
        console.error("Failed to load figure-equipment data", err);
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
  }, [props.tableFigureId]);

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

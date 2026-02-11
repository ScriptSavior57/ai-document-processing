"use client";

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Link from "next/link";

import { CustomTable } from "../common/custom-heroui/custom-table";
import IdWithTooltip from "../common/IdWithTooltip";
import LoadingIndicator from "../common/loading-indicator";

import { tableFigureRelationService as figureRelationService } from "@/lib/services/table-figure-relation-service";
import { getFirstGenerationId } from "@/utils/job-utils";
import { DrawingFigurePaginatedResponseType } from "@/types/relation-types";

type FigureDrawingTableProps = {
  figureId?: string;
  jobId?: string;
  generationId?: string;
  drawingNameFilter?: string;
};

export default function FigureDrawingTable(props: FigureDrawingTableProps) {
  const { t } = useTranslation("figures");
  const { t: tCommon } = useTranslation("common");
  const [data, setData] = useState<DrawingFigurePaginatedResponseType>({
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
      key: "figureName",
      label: t("figureName"),
      width: "20%",
      renderCell: (item: any) => item.tableFigure?.name || "",
    },
    {
      key: "drawingName",
      label: tCommon("drawingName"),
      width: "20%",
      renderCell: (item: any) =>
        item.drawing?.id
          ? (() => {
              const genId =
                props.generationId ||
                firstGenerationByJob[item.tableFigure?.jobId];

              if (!genId) {
                return <span>{item.drawing?.name || "—"}</span>;
              }

              const href = `/jobs/${item.tableFigure?.jobId}/generations/${genId}/drawing/${item.drawing?.id}?highlightIds=${item.id}`;

              return (
                <Link className="text-main-primary underline" href={href}>
                  {item.drawing?.name || "—"}
                </Link>
              );
            })()
          : item.drawing?.name || "—",
    },
    {
      key: "boundaryPoints",
      label: tCommon("boundaryPoints"),
      width: "40%",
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
    setLoading(true);
    const params = {
      figureId: props.figureId,
      expand: true,
      fetchAll: true,
    };

    figureRelationService
      .getFigureDrawings(params)
      .then((res) => {
        setData(res);
        console.log("Figure-Drawing: ", res);
      })
      .catch((err) => {
        console.error("Failed to load figure-drawing data", err);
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
  }, [props.figureId, props.drawingNameFilter]);

  useEffect(() => {
    const jobIds = Array.from(
      new Set(
        data.items
          .map((item: any) => item.tableFigure?.jobId)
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

  const filteredItems = props.drawingNameFilter
    ? data.items.filter((item: any) =>
        item.drawing?.name
          ?.toLowerCase()
          .includes(props.drawingNameFilter!.toLowerCase()),
      )
    : data.items;

  return <CustomTable columns={columns} items={filteredItems} />;
}

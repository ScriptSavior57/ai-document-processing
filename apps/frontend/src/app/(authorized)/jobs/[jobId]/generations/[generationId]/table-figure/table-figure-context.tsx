"use client";

import type { TableFigureResponseType } from "@/types/table-figure-types";
import type { FigureContextInterface } from "./table-figure-context.interface";

import React, { createContext, useState, useCallback, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import { useAuth } from "../../../../../../auth-context";

import { tableFigureService } from "@/lib/services/table-figure-service";

export const FigureContext = createContext<FigureContextInterface>({
  figures: [],
  setFigures: () => {},
  loadingFigures: false,
  setLoadingFigures: () => {},
  page: 1,
  setPage: () => {},
  countPerPage: 10,
  setCountPerPage: () => {},
  totalPages: 1,
  setTotalPages: () => {},
  totalCount: 0,
  setTotalCount: () => {},
  fetchFigures: () => {},
  currentJobId: null,
  setCurrentJobId: () => {},
  search: "",
  setSearch: () => {},
  hasFetched: false,
});

export const FigureProvider = ({ children }: { children: React.ReactNode }) => {
  const { user } = useAuth();
  const { t: tCommon } = useTranslation("common");
  const [figures, setFigures] = useState<TableFigureResponseType[]>([]);
  const [page, setPage] = useState<number>(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [loadingFigures, setLoadingFigures] = useState<boolean>(false);
  const [hasFetched, setHasFetched] = useState<boolean>(false);
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [search, setSearch] = useState<string>("");

  const fetchFigures = useCallback(
    async (jobId?: string) => {
      const targetJobId = jobId || currentJobId;

      if (!user?.id || !targetJobId || loadingFigures || !navigator.onLine)
        return;

      setLoadingFigures(true);

      try {
        const tableFigureData = await tableFigureService.getTableFigures(
          page,
          countPerPage,
          targetJobId,
          search?.trim() || undefined,
        );

        if (tableFigureData) {
          const processedTableFigures =
            tableFigureData.items?.map((item: TableFigureResponseType) => ({
              ...item,
              extractedType:
                item.extractedType === null ? undefined : item.extractedType,
              uploadedDrawingType:
                item.uploadedDrawingType === null
                  ? undefined
                  : item.uploadedDrawingType,
              columns:
                item.columns === null
                  ? null
                  : typeof item.columns === "string"
                    ? item.columns === "null"
                      ? null
                      : JSON.parse(item.columns)
                    : item.columns,
              records:
                item.records === null
                  ? null
                  : typeof item.records === "string"
                    ? item.records === "null"
                      ? null
                      : JSON.parse(item.records)
                    : item.records,
              jobId: item.jobId === null ? undefined : item.jobId,
              deletedAt: item.deletedAt === null ? undefined : item.deletedAt,
            })) || [];

          setFigures(processedTableFigures);
          if (tableFigureData.meta) {
            setTotalPages(tableFigureData.meta.totalPages || 0);
            setTotalCount(tableFigureData.meta.totalCount || 0);
          }
        }
        setHasFetched(true);
      } catch (error) {
        console.error("Figure Context - Error loading figures:", error);
        addToast({
          timeout: 5000,
          title: tCommon("error"),
          description: tCommon("failedToLoadData"),
          color: "danger",
        });
        setFigures([]);
        setTotalPages(1);
        setTotalCount(0);
      } finally {
        setLoadingFigures(false);
      }
    },
    [user?.id, page, countPerPage, search, tCommon, currentJobId],
  );

  useEffect(() => {
    if (user?.id && currentJobId) {
      fetchFigures(currentJobId);
    }
  }, [user?.id, page, countPerPage, search, currentJobId]);

  return (
    <FigureContext.Provider
      value={{
        figures,
        setFigures,
        loadingFigures,
        setLoadingFigures,
        page,
        setPage,
        countPerPage,
        setCountPerPage,
        totalPages,
        setTotalPages,
        totalCount,
        setTotalCount,
        fetchFigures,
        currentJobId,
        setCurrentJobId,
        search,
        setSearch,
        hasFetched,
      }}
    >
      {children}
    </FigureContext.Provider>
  );
};

export default FigureContext;

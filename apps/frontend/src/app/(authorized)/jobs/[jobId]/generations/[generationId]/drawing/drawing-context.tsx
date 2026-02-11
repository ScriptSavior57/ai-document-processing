"use client";

import type { DrawingResponseType } from "@/types/drawing-types";
import type { DrawingContextType } from "./drawing-context.interface";

import { addToast } from "@heroui/react";
import React, {
  createContext,
  useState,
  useEffect,
  useCallback,
  ReactNode,
} from "react";
import { useTranslation } from "react-i18next";

import { useAuth } from "../../../../../../auth-context";

import { drawingService } from "@/lib/services/drawing-service";

const DrawingContext = createContext<DrawingContextType>({
  drawings: [],
  setDrawings: () => {},
  loadingDrawings: false,
  setLoadingDrawings: () => {},
  page: 1,
  setPage: () => {},
  countPerPage: 10,
  setCountPerPage: () => {},
  totalPages: 1,
  setTotalPages: () => {},
  totalCount: 0,
  setTotalCount: () => {},
  fetchDrawings: () => {},
  currentJobId: null,
  setCurrentJobId: () => {},
  search: "",
  setSearch: () => {},
  hasFetched: false,
});

export const DrawingProvider = ({ children }: { children: ReactNode }) => {
  const { user } = useAuth();
  const { t: tCommon } = useTranslation("common");
  const [drawings, setDrawings] = useState<DrawingResponseType[]>([]);
  const [page, setPage] = useState<number>(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [loadingDrawings, setLoadingDrawings] = useState<boolean>(false);
  const [hasFetched, setHasFetched] = useState<boolean>(false);
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [search, setSearch] = useState<string>("");

  const fetchDrawings = useCallback(
    async (jobId?: string) => {
      const targetJobId = jobId || currentJobId;

      if (!user?.id || !targetJobId || loadingDrawings || !navigator.onLine)
        return;

      setLoadingDrawings(true);

      try {
        const drawingData = await drawingService.getDrawings({
          jobId: targetJobId,
          page,
          countPerPage,
          search: search?.trim() || undefined,
        });

        if (drawingData) {
          const processedDrawings =
            drawingData.items?.map((item: DrawingResponseType) => ({
              ...item,
              uploadedDrawingType:
                item.uploadedDrawingType === null
                  ? undefined
                  : item.uploadedDrawingType,
              extractedType:
                item.extractedType === null ? undefined : item.extractedType,
              deletedAt: item.deletedAt === null ? undefined : item.deletedAt,
            })) || [];

          setDrawings(processedDrawings);
          if (drawingData.meta) {
            setTotalPages(drawingData.meta.totalPages || 0);
            setTotalCount(drawingData.meta.totalCount || 0);
          }
        }
        setHasFetched(true);
      } catch (error) {
        console.error("Drawing Context - Error loading drawings:", error);
        addToast({
          timeout: 5000,
          title: tCommon("error"),
          description: tCommon("failedToLoadData"),
          color: "danger",
        });
        setDrawings([]);
        setTotalPages(0);
        setTotalCount(0);
      } finally {
        setLoadingDrawings(false);
      }
    },
    [user?.id, page, countPerPage, search, tCommon, currentJobId],
  );

  useEffect(() => {
    if (currentJobId && user?.id) {
      fetchDrawings(currentJobId);
    }
  }, [currentJobId, user?.id, page, countPerPage, search]);

  function handleSetCurrentJobId(jobId: string | null) {
    if (jobId !== currentJobId) {
      setPage(1);
      setSearch("");
      setHasFetched(false);
    }
    setCurrentJobId(jobId);
  }

  return (
    <DrawingContext.Provider
      value={{
        drawings,
        setDrawings,
        loadingDrawings,
        setLoadingDrawings,
        page,
        setPage,
        countPerPage,
        setCountPerPage,
        totalPages,
        setTotalPages,
        totalCount,
        setTotalCount,
        fetchDrawings,
        currentJobId,
        setCurrentJobId: handleSetCurrentJobId,
        search,
        setSearch,
        hasFetched,
      }}
    >
      {children}
    </DrawingContext.Provider>
  );
};

// Legacy export for backward compatibility
export const DiagramProvider = DrawingProvider;
export const DiagramContext = DrawingContext;

export default DrawingContext;

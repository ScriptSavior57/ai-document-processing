"use client";

import type { FloorResponseType } from "@/types/floor-types";
import type { FloorContextInterface } from "./floor-context.interface";

import { createContext, useState, useCallback, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import { useAuth } from "../../../../../../auth-context";

import { floorService } from "@/lib/services/floor-service";

export const FloorContext = createContext<FloorContextInterface>({
  floors: [],
  setFloors: () => {},
  loadingFloors: false,
  setLoadingFloors: () => {},
  page: 1,
  setPage: () => {},
  countPerPage: 10,
  setCountPerPage: () => {},
  totalPages: 1,
  setTotalPages: () => {},
  totalCount: 0,
  setTotalCount: () => {},
  search: "",
  setSearch: () => {},
  jobId: "",
  setJobId: () => {},
  fetchFloors: () => {},
  hasFetched: false,
});

export const FloorProvider = ({ children }: { children: React.ReactNode }) => {
  const { user } = useAuth();
  const { t: tCommon } = useTranslation("common");
  const [floors, setFloors] = useState<FloorResponseType[]>([]);
  const [page, setPage] = useState<number>(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [search, setSearch] = useState<string>("");
  const [jobId, setJobId] = useState<string>("");
  const [loadingFloors, setLoadingFloors] = useState<boolean>(false);
  const [hasFetched, setHasFetched] = useState<boolean>(false);

  const fetchFloors = useCallback(async () => {
    if (!user?.id || !jobId || loadingFloors || !navigator.onLine) return;

    setLoadingFloors(true);
    try {
      const floorData = await floorService.getFloors({
        page,
        countPerPage,
        search: search?.trim() || undefined,
        jobId,
      });

      setFloors(floorData.items || []);
      setTotalPages(floorData.meta?.totalPages || 0);
      setTotalCount(floorData.meta?.totalCount || 0);
      setHasFetched(true);
    } catch (error) {
      console.error("Floor Context - Error loading floors:", error);
      addToast({
        timeout: 5000,
        title: tCommon("error"),
        description: tCommon("failedToLoadData"),
        color: "danger",
      });
      setFloors([]);
      setTotalPages(0);
      setTotalCount(0);
    } finally {
      setLoadingFloors(false);
    }
  }, [user?.id, jobId, page, countPerPage, search, tCommon]);

  useEffect(() => {
    if (user?.id && jobId) {
      fetchFloors();
    }
  }, [user?.id, jobId, page, countPerPage, search]);

  return (
    <FloorContext.Provider
      value={{
        floors,
        setFloors,
        loadingFloors,
        setLoadingFloors,
        page,
        setPage,
        countPerPage,
        setCountPerPage,
        totalPages,
        setTotalPages,
        totalCount,
        setTotalCount,
        search,
        setSearch,
        jobId,
        setJobId,
        fetchFloors,
        hasFetched,
      }}
    >
      {children}
    </FloorContext.Provider>
  );
};

export default FloorContext;

"use client";

import type { RoomResponseType } from "@/types/room-types";
import type { RoomContextInterface } from "./room-context.interface";

import { createContext, useState, useCallback, useEffect } from "react";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import { useAuth } from "../../../../../../auth-context";

import { roomService } from "@/lib/services/room-service";

export const RoomContext = createContext<RoomContextInterface>({
  rooms: [],
  setRooms: () => {},
  loadingRooms: false,
  setLoadingRooms: () => {},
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
  fetchRooms: () => {},
  hasFetched: false,
});

export const RoomProvider = ({ children }: { children: React.ReactNode }) => {
  const { user } = useAuth();
  const { t: tCommon } = useTranslation("common");
  const [rooms, setRooms] = useState<RoomResponseType[]>([]);
  const [page, setPage] = useState<number>(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [search, setSearch] = useState<string>("");
  const [jobId, setJobId] = useState<string>("");
  const [loadingRooms, setLoadingRooms] = useState<boolean>(false);
  const [hasFetched, setHasFetched] = useState<boolean>(false);

  const fetchRooms = useCallback(async () => {
    if (!user?.id || !jobId || loadingRooms || !navigator.onLine) return;

    setLoadingRooms(true);
    try {
      const roomData = await roomService.getRooms({
        jobId,
        page,
        countPerPage,
        search: search?.trim() || undefined,
      });

      setRooms(roomData.items || []);
      setTotalPages(roomData.meta?.totalPages || 0);
      setTotalCount(roomData.meta?.totalCount || 0);
      setHasFetched(true);
    } catch (error) {
      console.error("Room Context - Error loading rooms:", error);
      addToast({
        timeout: 5000,
        title: tCommon("error"),
        description: tCommon("failedToLoadData"),
        color: "danger",
      });
      setRooms([]);
      setTotalPages(0);
      setTotalCount(0);
    } finally {
      setLoadingRooms(false);
    }
  }, [user?.id, jobId, page, countPerPage, search, tCommon]);

  useEffect(() => {
    if (user?.id && jobId) {
      fetchRooms();
    }
  }, [user?.id, jobId, page, countPerPage, search]);

  // Reset hasFetched when jobId changes to trigger refetch
  useEffect(() => {
    if (jobId) {
      setHasFetched(false);
      setPage(1);
      setSearch("");
    }
  }, [jobId]);

  return (
    <RoomContext.Provider
      value={{
        rooms,
        setRooms,
        loadingRooms,
        setLoadingRooms,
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
        fetchRooms,
        hasFetched,
      }}
    >
      {children}
    </RoomContext.Provider>
  );
};

export default RoomContext;

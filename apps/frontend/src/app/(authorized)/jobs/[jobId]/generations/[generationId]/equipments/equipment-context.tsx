"use client";

import type { EquipmentResponseType } from "@/types/equipment-types";
import type { EquipmentContextType } from "./equipment-context.interface";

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

import { equipmentService } from "@/lib/services/equipment-service";

const EquipmentContext = createContext<EquipmentContextType>({
  equipments: [],
  loadingEquipments: false,
  page: 1,
  setPage: () => {},
  countPerPage: 10,
  setCountPerPage: () => {},
  totalPages: 1,
  totalCount: 0,
  search: "",
  setSearch: () => {},
  fetchEquipments: async () => {},
  currentJobId: null,
  setCurrentJobId: () => {},
  getEquipmentById: () => undefined,
  hasFetched: false,
});

export const EquipmentProvider = ({ children }: { children: ReactNode }) => {
  const { user } = useAuth();
  const { t: tCommon } = useTranslation("common");
  const [equipments, setEquipments] = useState<EquipmentResponseType[]>([]);
  const [loadingEquipments, setLoadingEquipments] = useState(false);
  const [page, setPage] = useState(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [search, setSearch] = useState<string>("");
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [hasFetched, setHasFetched] = useState<boolean>(false);

  const fetchEquipments = useCallback(
    async (jobId: string) => {
      if (!user?.id || loadingEquipments || !navigator.onLine) return;

      setLoadingEquipments(true);

      try {
        const response = await equipmentService.getEquipments({
          jobId,
          page,
          countPerPage,
          search: search?.trim() || undefined,
        });

        setEquipments(response?.items || []);
        if (response?.meta) {
          setTotalPages(response.meta.totalPages || 1);
          setTotalCount(response.meta.totalCount || 0);
        }
        setHasFetched(true);
      } catch {
        addToast({
          timeout: 5000,
          title: tCommon("error"),
          description: tCommon("failedToLoadData"),
          color: "danger",
        });
        setEquipments([]);
        setTotalPages(1);
        setTotalCount(0);
      } finally {
        setLoadingEquipments(false);
      }
    },
    [user?.id, page, countPerPage, search, tCommon, currentJobId],
  );

  useEffect(() => {
    if (currentJobId && user?.id) {
      fetchEquipments(currentJobId);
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

  function getEquipmentById(
    equipmentId: string,
  ): EquipmentResponseType | undefined {
    return equipments.find(
      (el: EquipmentResponseType) => el.id === equipmentId,
    );
  }

  return (
    <EquipmentContext.Provider
      value={{
        equipments,
        loadingEquipments,
        page,
        setPage,
        countPerPage,
        setCountPerPage,
        totalPages,
        totalCount,
        search,
        setSearch,
        fetchEquipments,
        currentJobId,
        setCurrentJobId: handleSetCurrentJobId,
        getEquipmentById,
        hasFetched,
      }}
    >
      {children}
    </EquipmentContext.Provider>
  );
};

export default EquipmentContext;

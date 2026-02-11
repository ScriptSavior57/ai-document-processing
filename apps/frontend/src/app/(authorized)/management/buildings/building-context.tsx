import type { BuildingExpandResponseType } from "@/types/building-types";
import type { BuildingContextInterface } from "./building-context.interface";

import React, {
  createContext,
  useState,
  useCallback,
  useEffect,
  useMemo,
} from "react";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";
import debounce from "lodash/debounce";

import { useAuth } from "../../../auth-context";

import { buildingService } from "@/lib/services/building-service";

const BuildingContext = createContext<BuildingContextInterface>({
  buildings: [],
  setBuildings: () => {},
  loadingBuildings: false,
  setLoadingBuildings: () => {},
  page: 1,
  setPage: () => {},
  countPerPage: 10,
  setCountPerPage: () => {},
  totalPages: 1,
  setTotalPages: () => {},
  totalCount: 0,
  setTotalCount: () => {},
  fetchBuildings: () => {},
  search: "",
  setSearch: () => {},
  sortBy: "created_at:desc",
  setSortBy: () => {},
  hasFetched: false,
});

export const BuildingProvider = ({
  children,
}: {
  children: React.ReactNode;
}) => {
  const { user, hasRole } = useAuth();
  const { t: tCommon } = useTranslation("common");
  const [buildings, setBuildings] = useState<BuildingExpandResponseType[]>([]);
  const [page, setPage] = useState<number>(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [loadingBuildings, setLoadingBuildings] = useState<boolean>(false);
  const [search, setSearch] = useState<string>("");
  const [sortBy, setSortBy] = useState<string>("created_at:desc");
  const [hasFetched, setHasFetched] = useState<boolean>(false);

  const loadBuildings = useCallback(async () => {
    if (!user?.id || !navigator.onLine || !hasRole(["MANAGER"])) return;

    setLoadingBuildings(true);
    try {
      const buildingData = await buildingService.getBuildings(
        page,
        countPerPage,
        true,
        false,
        search?.trim() || undefined,
        sortBy || undefined,
      );

      setBuildings(buildingData.items || []);
      setTotalPages(buildingData.meta.totalPages || 0);
      setTotalCount(buildingData.meta.totalCount || 0);
      setHasFetched(true);
    } catch (error) {
      console.error("Error loading buildings:", error);
      addToast({
        timeout: 5000,
        title: tCommon("error"),
        description: tCommon("failedToLoadData"),
        color: "danger",
      });
    } finally {
      setLoadingBuildings(false);
    }
  }, [user?.id, page, countPerPage, search, sortBy, hasRole, tCommon]);

  const debouncedLoadBuildings = useMemo(
    () => debounce(loadBuildings, 300),
    [loadBuildings],
  );

  useEffect(() => {
    if (user?.id && hasRole(["MANAGER"])) {
      debouncedLoadBuildings();
    }

    return () => {
      debouncedLoadBuildings.cancel();
    };
  }, [user?.id, hasRole, debouncedLoadBuildings]);

  const fetchBuildings = useCallback(() => {
    loadBuildings();
  }, [loadBuildings]);

  return (
    <BuildingContext.Provider
      value={{
        buildings,
        setBuildings,
        loadingBuildings,
        setLoadingBuildings,
        page,
        setPage,
        countPerPage,
        setCountPerPage,
        totalPages,
        setTotalPages,
        totalCount,
        setTotalCount,
        fetchBuildings,
        search,
        setSearch,
        sortBy,
        setSortBy,
        hasFetched,
      }}
    >
      {children}
    </BuildingContext.Provider>
  );
};

export default BuildingContext;

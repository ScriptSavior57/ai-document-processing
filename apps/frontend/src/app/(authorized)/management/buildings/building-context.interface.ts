import type { BuildingExpandResponseType } from "@/types/building-types";

export interface BuildingContextInterface {
  buildings: BuildingExpandResponseType[];
  setBuildings: (buildings: BuildingExpandResponseType[]) => void;
  loadingBuildings: boolean;
  setLoadingBuildings: (loading: boolean) => void;
  page: number;
  setPage: (page: number) => void;
  countPerPage: number;
  setCountPerPage: (countPerPage: number) => void;
  totalPages: number;
  setTotalPages: (totalPages: number) => void;
  totalCount: number;
  setTotalCount: (totalCount: number) => void;
  search: string;
  setSearch: (search: string) => void;
  sortBy: string;
  setSortBy: (sortBy: string) => void;
  fetchBuildings: () => void;
  hasFetched: boolean;
}

import type { FloorResponseType } from "@/types/floor-types";

export interface FloorContextInterface {
  floors: FloorResponseType[];
  setFloors: (floors: FloorResponseType[]) => void;
  loadingFloors: boolean;
  setLoadingFloors: (loadingFloors: boolean) => void;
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
  jobId: string;
  setJobId: (jobId: string) => void;
  fetchFloors: () => void;
  hasFetched: boolean;
}

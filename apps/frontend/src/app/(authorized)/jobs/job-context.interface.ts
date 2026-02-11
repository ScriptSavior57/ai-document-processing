import type { JobResponseType } from "@/types/job-types";

export type SearchType = "jobNumber" | "name";

export interface JobContextInterface {
  jobs: JobResponseType[];
  setJobs: (jobs: JobResponseType[]) => void;
  loadingJobs: boolean; // Keep as loadingJobs for compatibility
  setLoadingJobs: (loading: boolean) => void; // Keep as loadingJobs for compatibility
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
  searchType: SearchType;
  setSearchType: (searchType: SearchType) => void;
  sortBy: string;
  setSortBy: (sortBy: string) => void;
  fetchJobs: () => Promise<void>; // Keep as fetchJobs for compatibility
  hasFetched: boolean;
}

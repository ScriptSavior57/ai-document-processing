import type { TableFigureResponseType } from "@/types/table-figure-types";

export interface FigureContextInterface {
  figures: TableFigureResponseType[];
  setFigures: (figures: TableFigureResponseType[]) => void;
  loadingFigures: boolean;
  setLoadingFigures: (loadingFigures: boolean) => void;
  page: number;
  setPage: (page: number) => void;
  countPerPage: number;
  setCountPerPage: (countPerPage: number) => void;
  totalPages: number;
  setTotalPages: (totalPages: number) => void;
  totalCount: number;
  setTotalCount: (totalCount: number) => void;
  fetchFigures: (jobId?: string) => void;
  currentJobId: string | null;
  setCurrentJobId: (jobId: string | null) => void;
  search: string;
  setSearch: (search: string) => void;
  hasFetched: boolean;
}

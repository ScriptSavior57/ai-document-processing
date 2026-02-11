import type { DrawingResponseType } from "@/types/drawing-types";

// New drawing context interface
export interface DrawingContextType {
  drawings: DrawingResponseType[];
  setDrawings: (drawings: DrawingResponseType[]) => void;
  loadingDrawings: boolean;
  setLoadingDrawings: (loadingDrawings: boolean) => void;
  page: number;
  setPage: (page: number) => void;
  countPerPage: number;
  setCountPerPage: (countPerPage: number) => void;
  totalPages: number;
  setTotalPages: (totalPages: number) => void;
  totalCount: number;
  setTotalCount: (totalCount: number) => void;
  fetchDrawings: (jobId?: string) => void;
  currentJobId: string | null;
  setCurrentJobId: (jobId: string | null) => void;
  search: string;
  setSearch: (search: string) => void;
  hasFetched: boolean;
}

// Legacy diagram context interface (for backward compatibility)
export interface DiagramContextType extends DrawingContextType {
  diagrams: DrawingResponseType[];
  setDiagrams: (diagrams: DrawingResponseType[]) => void;
  loadingDiagrams: boolean;
  setLoadingDiagrams: (loadingDiagrams: boolean) => void;
  fetchDiagrams: (jobId?: string) => void;
}

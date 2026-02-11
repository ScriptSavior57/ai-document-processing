import type { RoomResponseType } from "@/types/room-types";

export interface RoomContextInterface {
  rooms: RoomResponseType[];
  setRooms: (rooms: RoomResponseType[]) => void;
  loadingRooms: boolean;
  setLoadingRooms: (loadingRooms: boolean) => void;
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
  fetchRooms: () => void;
  hasFetched: boolean;
}

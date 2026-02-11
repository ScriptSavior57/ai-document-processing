import type { UserResponseType } from "@/types/user-types";

export interface UserContextInterface {
  users: UserResponseType[];
  setUsers: (users: UserResponseType[]) => void;
  loadingUsers: boolean;
  setLoadingUsers: (loadingUsers: boolean) => void;
  page: number;
  setPage: (page: number) => void;
  countPerPage: number;
  setCountPerPage: (countPerPage: number) => void;
  totalPages: number;
  setTotalPages: (totalPages: number) => void;
  totalCount: number;
  setTotalCount: (totalCount: number) => void;
  fetchUsers: () => Promise<void>;
  search: string;
  setSearch: (search: string) => void;
  sortBy: string;
  setSortBy: (sortBy: string) => void;
  hasFetched: boolean;
}

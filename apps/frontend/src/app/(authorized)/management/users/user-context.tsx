import type { UserResponseType } from "@/types/user-types";
import type { UserContextInterface } from "./user-context.interface";

import React, { createContext, useState, useCallback, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";

import { useAuth } from "../../../auth-context";

import { userService } from "@/lib/services/user-service";

export const UserContext = createContext<UserContextInterface>({
  users: [],
  setUsers: () => {},
  loadingUsers: false,
  setLoadingUsers: () => {},
  page: 1,
  setPage: () => {},
  countPerPage: 10,
  setCountPerPage: () => {},
  totalPages: 1,
  setTotalPages: () => {},
  totalCount: 0,
  setTotalCount: () => {},
  fetchUsers: async () => {},
  search: "",
  setSearch: () => {},
  sortBy: "created_at:desc",
  setSortBy: () => {},
  hasFetched: false,
});

export const UserProvider = ({ children }: { children: React.ReactNode }) => {
  const { user, hasRole } = useAuth();
  const { t: tCommon } = useTranslation("common");
  const [users, setUsers] = useState<UserResponseType[]>([]);
  const [page, setPage] = useState<number>(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [loadingUsers, setLoadingUsers] = useState<boolean>(false);
  const [search, setSearch] = useState<string>("");
  const [sortBy, setSortBy] = useState<string>("created_at:desc");
  const [hasFetched, setHasFetched] = useState<boolean>(false);

  const fetchUsers = useCallback(async () => {
    // Only fetch users if user has permission to manage users (MANAGER role)
    if (!user?.id || loadingUsers || !navigator.onLine || !hasRole(["MANAGER"]))
      return;

    setLoadingUsers(true);
    try {
      const userData = await userService.getUsers(
        page,
        countPerPage,
        search?.trim() || undefined,
        sortBy || undefined,
      );

      setUsers(userData.items || []);
      setTotalPages(userData.meta.totalPages || 0);
      setTotalCount(userData.meta.totalCount || 0);
      setHasFetched(true);
    } catch (error) {
      console.error("Error loading users:", error);
      addToast({
        timeout: 5000,
        title: tCommon("error"),
        description: tCommon("failedToLoadData"),
        color: "danger",
      });
    } finally {
      setLoadingUsers(false);
    }
  }, [user?.id, page, countPerPage, search, sortBy]);

  useEffect(() => {
    // Only attempt to fetch if user has the required role
    if (user?.id && hasRole(["MANAGER"])) {
      fetchUsers();
    }
  }, [user?.id, page, countPerPage, search, sortBy]);

  return (
    <UserContext.Provider
      value={{
        users,
        setUsers,
        loadingUsers,
        setLoadingUsers,
        page,
        setPage,
        countPerPage,
        setCountPerPage,
        totalPages,
        setTotalPages,
        totalCount,
        setTotalCount,
        fetchUsers,
        search,
        setSearch,
        sortBy,
        setSortBy,
        hasFetched,
      }}
    >
      {children}
    </UserContext.Provider>
  );
};

export default UserContext;

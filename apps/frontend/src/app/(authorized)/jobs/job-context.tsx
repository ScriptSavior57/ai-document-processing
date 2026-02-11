"use client";

import type { JobResponseType } from "@/types/job-types";
import type { JobContextInterface, SearchType } from "./job-context.interface";

import React, { createContext, useState, useCallback, useEffect } from "react";

import { useAuth } from "../../auth-context";

import { jobService } from "@/lib/services/job-service";

export const JobContext = createContext<JobContextInterface>({
  jobs: [],
  setJobs: () => {},
  loadingJobs: false,
  setLoadingJobs: () => {},
  page: 1,
  setPage: () => {},
  countPerPage: 10,
  setCountPerPage: () => {},
  totalPages: 1,
  setTotalPages: () => {},
  totalCount: 0,
  setTotalCount: () => {},
  search: "",
  setSearch: () => {},
  searchType: "jobNumber",
  setSearchType: () => {},
  sortBy: "created_at:desc",
  setSortBy: () => {},
  fetchJobs: async () => {},
  hasFetched: false,
});

export const JobProvider = ({ children }: { children: React.ReactNode }) => {
  const { user } = useAuth();
  const [jobs, setJobs] = useState<JobResponseType[]>([]);
  const [page, setPage] = useState<number>(1);
  const [countPerPage, setCountPerPage] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [search, setSearch] = useState<string>("");
  const [searchType, setSearchType] = useState<SearchType>("jobNumber");
  const [sortBy, setSortBy] = useState<string>("created_at:desc");
  const [loadingJobs, setLoadingJobs] = useState<boolean>(false);
  const [hasFetched, setHasFetched] = useState<boolean>(false);

  const fetchJobs = useCallback(async () => {
    // Only fetch jobs if user has permission to manage jobs
    const allowedRoles = ["ADMINISTRATOR", "MANAGER", "EDITOR"];
    const userRole = user?.role;
    const hasRequiredRole = userRole && allowedRoles.includes(userRole);

    if (!user?.id || loadingJobs || !navigator.onLine || !hasRequiredRole)
      return;

    setLoadingJobs(true);
    try {
      console.log("Job search params:", {
        page,
        countPerPage,
        search: search || undefined,
        searchType: searchType,
        sortBy: sortBy || undefined,
      });
      const jobData = await jobService.getJobs({
        page,
        countPerPage,
        search: search || undefined,
        searchType: searchType,
        sortBy: sortBy || undefined,
      });

      setJobs(jobData.items || []);
      setTotalPages(jobData.meta.totalPages || 0);
      setTotalCount(jobData.meta.totalCount || 0);
      setHasFetched(true);
    } catch (error) {
      // eslint-disable-next-line no-console

      console.error("Error loading jobs:", error);
    } finally {
      setLoadingJobs(false);
    }
  }, [user?.id, user?.role, page, countPerPage, search, searchType, sortBy]);

  useEffect(() => {
    // Only attempt to fetch if user has the required role
    const allowedRoles = ["ADMINISTRATOR", "MANAGER", "EDITOR"];
    const userRole = user?.role;
    const hasRequiredRole = userRole && allowedRoles.includes(userRole);

    // Don't fetch if already loading, offline, or user doesn't have required role
    if (!user?.id || !hasRequiredRole || loadingJobs || !navigator.onLine) {
      return;
    }

    fetchJobs();
    // Note: loadingJobs is intentionally NOT in dependencies to avoid re-running
    // when loading state changes. The guard above prevents concurrent fetches.
  }, [user?.id, user?.role, page, countPerPage, search, searchType, sortBy]);

  return (
    <JobContext.Provider
      value={{
        jobs: jobs,
        setJobs: setJobs,
        loadingJobs: loadingJobs,
        setLoadingJobs: setLoadingJobs,
        page,
        setPage,
        countPerPage,
        setCountPerPage,
        totalPages,
        setTotalPages,
        totalCount,
        setTotalCount,
        search,
        setSearch,
        searchType,
        setSearchType,
        sortBy,
        setSortBy,
        fetchJobs: fetchJobs,
        hasFetched,
      }}
    >
      {children}
    </JobContext.Provider>
  );
};

export default JobContext;

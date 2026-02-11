"use client";

import type {
  JobDetailedResponseType,
  JobSummaryResponseType,
} from "@/types/job-types";

import React, { createContext, useContext } from "react";

type AnalyzeContextType = {
  job: JobDetailedResponseType | null;
  summaryData: JobSummaryResponseType | null;
  jobId: string;
  generationId: string;
};

const AnalyzeContext = createContext<AnalyzeContextType | undefined>(undefined);

export function AnalyzeProvider({
  children,
  job,
  summaryData,
  jobId,
  generationId,
}: {
  children: React.ReactNode;
  job: JobDetailedResponseType | null;
  summaryData: JobSummaryResponseType | null;
  jobId: string;
  generationId: string;
}) {
  return (
    <AnalyzeContext.Provider
      value={{
        job,
        summaryData,
        jobId,
        generationId,
      }}
    >
      {children}
    </AnalyzeContext.Provider>
  );
}

export function useAnalyze() {
  const context = useContext(AnalyzeContext);

  if (context === undefined) {
    throw new Error("useAnalyze must be used within AnalyzeProvider");
  }

  return context;
}

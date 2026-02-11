import React from "react";

import { AnalyzeProvider } from "./analyze-context";

import {
  getJobServer,
  getSummaryDataServer,
} from "@/lib/services/server-job-service";

type LayoutProps = {
  children: React.ReactNode;
  params: Promise<{
    jobId: string;
    generationId: string;
  }>;
};

export default async function AnalyzeLayout({ children, params }: LayoutProps) {
  const { jobId, generationId } = await params;

  // Fetch job and summary data on the server
  const [job, summaryData] = await Promise.all([
    getJobServer(jobId),
    getSummaryDataServer(jobId),
  ]);

  return (
    <AnalyzeProvider
      generationId={generationId}
      job={job}
      jobId={jobId}
      summaryData={summaryData}
    >
      {children}
    </AnalyzeProvider>
  );
}

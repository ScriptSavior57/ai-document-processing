import React from "react";

import { GenerationStatusGuard } from "../generation-status-guard";

import { SummaryContent } from "./summary-content";

import {
  getJobServer,
  getSummaryDataServer,
} from "@/lib/services/server-job-service";

type PageProps = {
  params: Promise<{
    jobId: string;
    generationId: string;
  }>;
};

export default async function JobsummaryPage({ params }: PageProps) {
  const { jobId, generationId } = await params;

  // Fetch job and summary data on the server
  const [job, summaryData] = await Promise.all([
    getJobServer(jobId),
    getSummaryDataServer(jobId),
  ]);

  return (
    <GenerationStatusGuard>
      <SummaryContent
        generationId={generationId}
        job={job}
        jobId={jobId}
        summaryData={summaryData}
      />
    </GenerationStatusGuard>
  );
}

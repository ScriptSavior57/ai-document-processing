"use client";

import React from "react";

import { JobProvider } from "./job-context";

/**
 * Layout for jobs routes
 * Provides JobContext for the jobs list page
 * Preserves state on navigation within jobs routes
 */
export default function JobsLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <JobProvider>{children}</JobProvider>;
}

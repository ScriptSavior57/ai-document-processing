"use client";

import React from "react";

import { ErrorBoundary } from "@/components/common/error-boundary";

/**
 * Layout for unauthorized routes (login, etc.)
 * Provides error boundary for unauthenticated pages
 * Preserves state on navigation within unauthorized routes
 * Note: Pages maintain their own styling/layout structure
 */
export default function UnauthorizedLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <ErrorBoundary>{children}</ErrorBoundary>;
}

"use client";

import React from "react";

import { FigureProvider } from "./table-figure-context";

/**
 * Layout for table-figure routes
 * Provides FigureContext for the table-figure list page
 * Preserves state on navigation within table-figure routes
 */
export default function TableFigureLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <FigureProvider>{children}</FigureProvider>;
}

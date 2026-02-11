"use client";

import React from "react";

import { FloorProvider } from "./floor-context";

/**
 * Layout for floor routes
 * Provides FloorContext for the floor list page
 * Preserves state on navigation within floor routes
 */
export default function FloorLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <FloorProvider>{children}</FloorProvider>;
}

"use client";

import React from "react";

import { BuildingProvider } from "./building-context";

/**
 * Layout for buildings management routes
 * Provides BuildingContext for the buildings management page
 * Preserves state on navigation within buildings management routes
 */
export default function BuildingsLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <BuildingProvider>{children}</BuildingProvider>;
}

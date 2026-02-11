"use client";

import React from "react";

import { GenerationStatusProvider } from "./generation-status-context";

/**
 * Layout for generation routes
 * Contexts are now provided by individual route layouts:
 * - DrawingContext -> drawing/layout.tsx
 * - EquipmentContext -> equipments/layout.tsx
 * - FloorContext -> floor/layout.tsx
 * - RoomContext -> room/layout.tsx
 * - TableFigureContext -> table-figure/layout.tsx
 *
 * GenerationStatusProvider is applied here to provide generation status to all routes
 */
export default function GenerationLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <GenerationStatusProvider>{children}</GenerationStatusProvider>;
}

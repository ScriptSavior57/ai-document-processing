"use client";

import React from "react";

import { EquipmentProvider } from "./equipment-context";

/**
 * Layout for equipment routes
 * Provides EquipmentContext for the equipment list page
 * Preserves state on navigation within equipment routes
 */
export default function EquipmentsLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <EquipmentProvider>{children}</EquipmentProvider>;
}

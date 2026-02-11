"use client";

import React from "react";

import { RoomProvider } from "./room-context";

/**
 * Layout for room routes
 * Provides RoomContext for the room list page
 * Preserves state on navigation within room routes
 */
export default function RoomLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <RoomProvider>{children}</RoomProvider>;
}

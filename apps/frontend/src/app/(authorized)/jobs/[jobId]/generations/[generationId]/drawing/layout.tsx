"use client";

import React from "react";

import { DrawingProvider } from "./drawing-context";

/**
 * Layout for drawing routes
 * Provides DrawingContext for the drawing list page
 * Preserves state on navigation within drawing routes
 */
export default function DrawingLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <DrawingProvider>{children}</DrawingProvider>;
}

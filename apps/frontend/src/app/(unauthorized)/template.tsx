"use client";

import React from "react";

/**
 * Template for unauthorized routes (login, etc.)
 * Similar to layout.tsx, but re-mounts and does not preserve state on navigation
 * Useful for "enter" animations when navigating to/from login page
 */
export default function UnauthorizedTemplate({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <div className="animate-fade-in">{children}</div>;
}

"use client";

import React from "react";

import { UserProvider } from "./user-context";

/**
 * Layout for users management routes
 * Provides UserContext for the users management page
 * Preserves state on navigation within users management routes
 */
export default function UsersLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <UserProvider>{children}</UserProvider>;
}

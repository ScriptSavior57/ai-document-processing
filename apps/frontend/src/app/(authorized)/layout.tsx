"use client";
import React from "react";

import LayoutCSR from "./layout.csr";

import { ErrorBoundary } from "@/components/common/error-boundary";
import { Topbar } from "@/components/layout/topbar";
import { Sidebar } from "@/components/layout";

export default function AuthProtectedLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <ErrorBoundary>
      <div className="flex h-screen flex-col">
        <Topbar />
        <div className="flex flex-1 overflow-hidden">
          <Sidebar />
          <main className="flex-1 overflow-y-auto p-4 bg-background-white-secondary">
            <LayoutCSR>{children}</LayoutCSR>
          </main>
        </div>
      </div>
    </ErrorBoundary>
  );
}

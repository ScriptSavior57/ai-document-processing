"use client";

import { useMemo } from "react";
import { usePathname } from "next/navigation";
import { useTranslation } from "react-i18next";

interface Breadcrumb {
  title: string;
  path: string;
}

export function useBreadcrumbs(): Breadcrumb[] {
  const pathname = usePathname();
  const { t } = useTranslation("navigation");

  const breadcrumbs = useMemo(() => {
    const segments = pathname.split("/").filter(Boolean);

    const pathArray: Breadcrumb[] = segments.map(
      (segment: string, index: number) => {
        const path = "/" + segments.slice(0, index + 1).join("/");

        // Handle specific page types and routes
        switch (segment) {
          case "management":
            return { title: t("management"), path };
          case "buildings":
            if (segments[index - 1] === "management") {
              return { title: t("buildingManagement"), path };
            }

            return { title: t("buildings"), path };
          case "users":
            if (segments[index - 1] === "management") {
              return { title: t("userManagement"), path };
            }

            return { title: t("users"), path };
          case "jobs":
            if (index === 0) {
              return { title: t("dashboard"), path: "/" };
            }

            return { title: t("jobs"), path };
          case "diagram":
            return { title: t("drawingList"), path };
          case "figure":
            return { title: t("tableFigureList"), path };
          case "table-figure":
            return { title: t("tableFigureList"), path };
          case "floor":
            return { title: t("floorList"), path };
          case "room":
            return { title: t("roomList"), path };
          case "equipments":
            if (segments[index - 2] === "jobs") {
              return { title: t("equipmentList"), path };
            }

            return { title: t("equipments"), path };
          case "summary":
            return { title: t("summary"), path };
          default:
            // Check if this is an ID segment (typically UUIDs or numeric IDs)
            if (isIdSegment(segment)) {
              const previousSegment = segments[index - 1];
              const nextSegment = segments[index + 1];

              // Handle detail pages
              if (nextSegment === undefined) {
                switch (previousSegment) {
                  case "jobs":
                    return { title: t("jobDetail"), path };
                  case "diagram":
                    return { title: t("drawingDetail"), path };
                  case "figure":
                    return { title: t("tableFigureDetail"), path };
                  case "table-figure":
                    return { title: t("tableFigureDetail"), path };
                  case "floor":
                    return { title: t("floorDetail"), path };
                  case "room":
                    return { title: t("roomDetail"), path };
                  case "equipments":
                    return { title: t("equipmentDetail"), path };
                  case "buildings":
                    return { title: t("buildingDetail"), path };
                  case "users":
                    return { title: t("userDetail"), path };
                  default:
                    return { title: t("detail"), path };
                }
              }

              // Handle job-based navigation
              if (previousSegment === "jobs") {
                return { title: t("job"), path };
              }

              // Generic ID handling
              return { title: formatSegmentTitle(segment), path };
            }

            // Handle diagram IDs specifically
            if (
              segments[index - 1] === "diagram" &&
              segments[index - 2] === "jobs"
            ) {
              return { title: t("drawingDetail"), path };
            }

            // Regular segment formatting
            return { title: formatSegmentTitle(segment), path };
        }
      },
    );

    // Ensure we always have a root item
    if (!pathArray.length) {
      pathArray.push({ title: t("dashboard"), path: "/" });
    }

    return pathArray;
  }, [pathname, t]);

  return breadcrumbs;
}

// Helper function to check if a segment is likely an ID
function isIdSegment(segment: string): boolean {
  // Check for UUID pattern
  const uuidPattern =
    /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  // Check for numeric ID
  const numericPattern = /^\d+$/;
  // Check for alphanumeric ID (common in many systems)
  const alphanumericPattern = /^[a-zA-Z0-9]{8,}$/;

  return (
    uuidPattern.test(segment) ||
    numericPattern.test(segment) ||
    alphanumericPattern.test(segment)
  );
}

// Helper function to format segment titles
function formatSegmentTitle(segment: string): string {
  return decodeURIComponent(segment)
    .replace(/-/g, " ")
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

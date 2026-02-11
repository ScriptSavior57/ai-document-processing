"use client";

import React from "react";
import Link from "next/link";
import { BreadcrumbItem, Breadcrumbs } from "@heroui/react";

import { FigureHomeIcon } from "@/components/icons";

interface Crumb {
  title: string;
  path: string;
}

interface BreadcrumbProps {
  crumbs: Crumb[];
}

export function Breadcrumb({ crumbs }: BreadcrumbProps) {
  if (!crumbs || crumbs.length === 0) {
    return (
      <div className="flex items-center" style={{ height: "21px" }}>
        <Breadcrumbs className="font-medium text-body-s">
          <BreadcrumbItem>
            <FigureHomeIcon className="w-5 h-5 text-main-primary" />
          </BreadcrumbItem>
        </Breadcrumbs>
      </div>
    );
  }

  return (
    <div
      className="flex items-center"
      style={{
        height: "21px",
      }}
    >
      <Breadcrumbs className="font-medium text-body-s">
        <BreadcrumbItem key="home">
          <Link href="/">
            <FigureHomeIcon className="w-5 h-5 text-main-primary" />
          </Link>
        </BreadcrumbItem>
        {crumbs.map((crumb, index) => {
          const isLast = index === crumbs.length - 1;

          return (
            <BreadcrumbItem
              key={`crumb-${index}`}
              className={isLast ? "text-text-black" : "text-text-grey"}
            >
              {isLast ? (
                crumb.title
              ) : (
                <Link href={crumb.path}>{crumb.title}</Link>
              )}
            </BreadcrumbItem>
          );
        })}
      </Breadcrumbs>
    </div>
  );
}

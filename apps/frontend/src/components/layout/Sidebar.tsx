"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useTranslation } from "react-i18next";

import {
  JobFillIcon,
  UserOutlineIcon,
  ApartmentOutlineIcon,
  ChevronLeft,
  ChevronRight,
} from "@/components/icons";
import { useAuth } from "@/app/auth-context";
import { useClientNavigation } from "@/hooks/useClientNavigation";

type MenuItem = {
  id: string;
  label: string;
  icon: React.ReactNode;
  href: string;
  disabled?: boolean;
  roles?: string[];
};

type SidebarProps = {
  className?: string;
};

export const Sidebar = ({ className = "" }: SidebarProps) => {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const pathname = usePathname();
  const { hasRole } = useAuth();
  const { handleLinkClick } = useClientNavigation();
  const { t: tUsers } = useTranslation("users");
  const { t: tBuildings } = useTranslation("buildings");
  const { t: tJobs } = useTranslation("jobs");

  const menuItems: MenuItem[] = [
    // Job Management
    {
      id: "job-management",
      label: tJobs("jobManagement"),
      icon: <JobFillIcon size={24} />,
      href: "/jobs",
      roles: ["ADMINISTRATOR", "MANAGER", "EDITOR"],
    },
    // User Management
    {
      id: "user-management",
      label: tUsers("userManagement"),
      icon: <UserOutlineIcon size={24} />,
      href: "/management/users",
      roles: ["MANAGER"],
    },
    // Building Management
    {
      id: "building-management",
      label: tBuildings("buildingManagement"),
      icon: <ApartmentOutlineIcon size={24} />,
      href: "/management/buildings",
      roles: ["MANAGER"],
    },
  ];

  const isActive = (href: string) => {
    if (href === "/jobs") {
      return pathname === "/jobs" || pathname.startsWith("/jobs/");
    }

    return pathname.startsWith(href);
  };

  const visibleItems = menuItems.filter((item) => {
    if (item.roles) {
      return hasRole(item.roles);
    }

    return true;
  });

  return (
    <aside
      className={`
        ${isCollapsed ? "w-[80px]" : "w-[246px]"} 
        min-h-full 
        bg-main-primary
        ${isCollapsed ? "pl-[15px] pr-[15px]" : "pl-[15px] pr-[15px]"}
        pt-[27px]
        pb-0
        transition-all duration-300 ease-in-out
        relative
        ${className}
      `}
    >
      <div
        className={`${isCollapsed ? "w-[50px]" : "w-[216px]"} flex flex-col gap-6`}
      >
        {visibleItems.map((item) => {
          const active = isActive(item.href);
          const disabled = item.disabled;

          if (disabled) {
            return (
              <div
                key={item.id}
                className={`
                  ${isCollapsed ? "w-[50px] justify-center" : "w-[216px]"}
                  h-[52px]
                  flex items-center gap-2.5
                  px-5 py-2.5
                  rounded-lg
                  text-text-disabled
                  cursor-not-allowed
                  transition-all duration-300
                `}
                title={isCollapsed ? item.label : undefined}
              >
                <div className="flex-shrink-0 opacity-50">{item.icon}</div>
                {!isCollapsed && (
                  <span className="text-body-m opacity-50 leading-tight">
                    {item.label}
                  </span>
                )}
              </div>
            );
          }

          return (
            <Link
              key={item.id}
              className={`
                ${isCollapsed ? "w-[50px] justify-center" : "w-[216px]"}
                h-[52px]
                flex items-center gap-2.5
                px-5 py-2.5
                rounded-lg
                transition-all duration-300
                ${
                  active
                    ? "bg-background-white text-main-primary shadow-sm rounded-lg"
                    : "text-text-white hover:bg-main-secondary hover:bg-opacity-30 rounded-lg"
                }
              `}
              href={item.href}
              prefetch={true}
              title={isCollapsed ? item.label : undefined}
              onClick={(event) => handleLinkClick(item.href, event)}
            >
              <div className="flex-shrink-0">{item.icon}</div>
              {!isCollapsed && (
                <span className="text-body-m-bold font-medium leading-tight">
                  {item.label}
                </span>
              )}
            </Link>
          );
        })}
      </div>

      {/* Collapse/Expand Toggle Button */}
      <button
        className="
          absolute 
          top-1/2 
          -translate-y-1/2 
          -right-4 
          w-8 
          h-8 
          bg-main-secondary 
          hover:bg-main-secondary/80 
          text-text-white 
          rounded-full 
          flex 
          items-center 
          justify-center 
          transition-all 
          duration-200 
          shadow-md 
          hover:shadow-lg
          z-10
        "
        title={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
        onClick={() => setIsCollapsed(!isCollapsed)}
      >
        {isCollapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
      </button>
    </aside>
  );
};

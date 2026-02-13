"use client";
import React from "react";
import {
  Dropdown,
  DropdownTrigger,
  DropdownMenu,
  DropdownItem,
} from "@heroui/dropdown";
import { Button } from "@heroui/button";
import { useRouter } from "next/navigation";
import {
  Link,
  Navbar,
  NavbarContent,
  NavbarItem,
  NavbarBrand,
} from "@heroui/react";
import { useTranslation } from "react-i18next";
import Image from "next/image";

import { useAuth } from "@/app/auth-context";
import { useAutoLogout } from "@/utils/useAutoLogout";
import { NotificationList } from "@/components/common/notification-list";

export function Topbar() {
  useAutoLogout();

  const { t, i18n } = useTranslation("navigation");
  const { user, logout, hasRole } = useAuth();
  const router = useRouter();

  const handleMenuClick = (key: string) => {
    switch (key) {
      case "management":
        router.push("/management");
        break;
      case "settings":
        router.push("/settings");
        break;
      case "logout":
        logout();
        break;
      default:
        break;
    }
  };

  // Get user display name and avatar
  const getUserDisplayName = (): string => {
    if (!user) return t("user");
    if (user.firstName && user.lastName) {
      if (i18n.language.startsWith("ja")) {
        return `${user.lastName} ${user.firstName}`;
      }

      return `${user.firstName} ${user.lastName}`;
    }

    return user.firstName || user.lastName || user.emailAddress || t("user");
  };

  return (
    <Navbar
      className="bg-white border-b border-gray-100 px-6 h-16"
      maxWidth="full"
    >
      {/* Left: Brand section with logo and app title */}
      <NavbarContent className="flex-shrink-0" justify="start">
        <NavbarBrand className="flex items-center gap-0 mr-0">
          <Link className="flex items-center gap-3 no-underline" href="/jobs">
            <div className="w-8 h-8 flex items-center justify-center">
              <Image
                alt="AI Drawing Analysis Logo"
                className="w-8 h-8"
                height={32}
                src="/images/logo.png"
                width={32}
              />
            </div>
            <span className="text-lg font-medium text-[#1E80CC]">
              AI Drawing Analysis
            </span>
          </Link>
        </NavbarBrand>
      </NavbarContent>

      {/* Right: Notifications and User account section */}
      <NavbarContent className="flex-shrink-0" justify="end">
        {hasRole(["MANAGER", "EDITOR"]) && (
          <NavbarItem>
            <NotificationList />
          </NavbarItem>
        )}
        <NavbarItem>
          <Dropdown placement="bottom-end">
            <DropdownTrigger>
              <Button
                className="p-0 h-auto bg-transparent hover:bg-gray-50 transition-colors rounded-lg"
                variant="light"
              >
                <div className="flex items-center gap-2 px-2 py-1">
                  <div className="w-8 h-8 bg-gray-800 rounded-full flex items-center justify-center">
                    <span
                      className="material-icons text-white"
                      style={{ fontSize: "26px" }}
                    >
                      person
                    </span>
                  </div>
                  <span className="text-sm font-medium text-gray-900">
                    {getUserDisplayName()}
                  </span>
                  <span
                    className="material-icons text-gray-600"
                    style={{ fontSize: "16px" }}
                  >
                    keyboard_arrow_down
                  </span>
                </div>
              </Button>
            </DropdownTrigger>
            <DropdownMenu
              aria-label={t("profileActions")}
              className="w-60"
              variant="flat"
              onAction={(key: React.Key) => handleMenuClick(key.toString())}
            >
              <DropdownItem key="profile" className="h-14 gap-2">
                <div className="flex flex-col">
                  <p className="text-sm font-semibold text-gray-900">
                    {t("signedAs")}
                  </p>
                  <p className="text-sm text-gray-600">
                    {getUserDisplayName()}
                  </p>
                </div>
              </DropdownItem>
              <DropdownItem
                key="logout"
                className="text-red-600"
                color="danger"
              >
                <div className="flex items-center gap-2">
                  <span className="material-icons" style={{ fontSize: "18px" }}>
                    logout
                  </span>
                  {t("logOut")}
                </div>
              </DropdownItem>
            </DropdownMenu>
          </Dropdown>
        </NavbarItem>
      </NavbarContent>
    </Navbar>
  );
}

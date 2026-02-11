"use client";

import { Card, CardHeader, CardBody } from "@heroui/card";
import { useRouter } from "next/navigation";
import { useMemo } from "react";
import { useTranslation } from "react-i18next";

import { useAuth } from "@/app/auth-context";

export default function ManagementPage() {
  const router = useRouter();
  const { user, isManager } = useAuth();
  const { t: tUsers } = useTranslation("users");
  const { t: tBuildings } = useTranslation("buildings");
  const { t: tJobs } = useTranslation("jobs");
  const { t: tNavigation } = useTranslation("navigation");

  const sections = useMemo(
    () => [
      {
        key: "users",
        title: tUsers("userManagement"),
        description: tUsers("manageUsersRolesPermissions"),
        visible: isManager(),
        path: "/management/users",
      },
      {
        key: "jobs",
        title: tJobs("jobManagement"),
        description: tJobs("manageJobsAndConfigurations"),
        visible: isManager(),
        path: "/jobs",
      },
      {
        key: "buildings",
        title: tBuildings("buildingManagement"),
        description: tBuildings("manageBuildingsAndDetails"),
        visible: isManager(),
        path: "/management/buildings",
      },
    ],
    [tUsers, tBuildings, tJobs, isManager],
  );

  if (!user) return null;

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="flex flex-col gap-6">
        <h1 className="text-2xl font-bold">{tNavigation("management")}</h1>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {sections.map(
            (section) =>
              section.visible && (
                <Card
                  key={section.key}
                  isPressable
                  aria-label={`Go to ${section.title}`}
                  className="hover:scale-[1.02] transition-transform"
                  onPress={() => router.push(section.path)}
                >
                  <CardHeader className="flex gap-3">
                    <div className="flex flex-col">
                      <p className="text-xl font-semibold">{section.title}</p>
                      <p className="text-small text-default-500">
                        {section.description}
                      </p>
                    </div>
                  </CardHeader>
                  <CardBody>
                    <div className="w-full p-2 text-center text-primary-600 font-medium bg-primary-50 rounded-md">
                      {section.title}
                    </div>
                  </CardBody>
                </Card>
              ),
          )}
        </div>
      </div>
    </div>
  );
}

"use client";

import type {
  JobDetailedResponseType,
  JobSummaryResponseType,
} from "@/types/job-types";

import React, { useState } from "react";
import { Button } from "@heroui/button";
import { useRouter } from "next/navigation";
import { Card, CardBody, CardHeader } from "@heroui/react";
import { Checkbox } from "@heroui/react";
import { useTranslation } from "react-i18next";
import { Download } from "lucide-react";

import { jobService } from "@/lib/services/job-service";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import { Heading } from "@/components/common/heading";
import { FileIcon } from "@/components/icons";

interface SummaryContentProps {
  job: JobDetailedResponseType | null;
  summaryData: JobSummaryResponseType | null;
  jobId: string;
  generationId: string;
}

export function SummaryContent({
  job,
  summaryData,
  jobId,
  generationId,
}: SummaryContentProps) {
  const router = useRouter();
  const [isDownloading, setIsDownloading] = useState(false);
  const [selectedDrawingTypes, setSelectedDrawingTypes] = useState<string[]>(
    [],
  );
  const [isAllSelected, setIsAllSelected] = useState(false);
  const [showAllFiles, setShowAllFiles] = useState(false);
  const { t } = useTranslation("summary");
  const { t: tJobs } = useTranslation("jobs");

  const breadcrumbItems = [
    { title: tJobs("detail.page.breadcrumbBase"), path: "/" },
    {
      title: job?.name || tJobs("detail.page.loadingJob"),
      path: `/jobs/${jobId}/generations/${generationId}`,
    },
    {
      title: t("summaryTitle"),
      path: `/jobs/${jobId}/generations/${generationId}/summary`,
    },
  ];

  const handleDownloadExcel = async () => {
    try {
      setIsDownloading(true);
      const drawingTypes = isAllSelected
        ? ["design", "structure", "electrical", "mechanical", "other"]
        : selectedDrawingTypes;

      await jobService.downloadSummaryExcel(jobId, drawingTypes);
    } catch (error) {
      console.error("Failed to download Excel file:", error);
      // TODO: Add toast notification for error handling
    } finally {
      setIsDownloading(false);
    }
  };

  const handleDrawingTypeChange = (type: string, checked: boolean) => {
    if (checked) {
      setSelectedDrawingTypes((prev) => [...prev, type]);
    } else {
      setSelectedDrawingTypes((prev) => prev.filter((t) => t !== type));
    }
  };

  const handleAllCheckChange = (checked: boolean) => {
    setIsAllSelected(checked);
    if (checked) {
      setSelectedDrawingTypes([]);
    }
  };

  const isDownloadEnabled = isAllSelected || selectedDrawingTypes.length > 0;

  const drawingTypeOptions = [
    { value: "design", label: t("design") },
    { value: "structure", label: t("structure") },
    { value: "electrical", label: t("electrical") },
    { value: "mechanical", label: t("mechanical") },
    { value: "other", label: t("other") },
  ];

  const formatDate = (dateString?: string) => {
    if (!dateString) return t("notAvailable");

    return new Date(dateString).toLocaleDateString("ja-JP");
  };

  const getDrawingTypeLabel = (type: string) => {
    const labels: { [key: string]: string } = {
      design: t("design"),
      structure: t("structure"),
      electrical: t("electrical"),
      mechanical: t("mechanical"),
      other: t("other"),
    };

    return labels[type as keyof typeof labels] || type;
  };

  const getEntityPath = (entityKey: string) => {
    const paths = {
      drawings: "drawing",
      figures: "figure",
      floors: "floor",
      rooms: "room",
      equipments: "equipments",
    };

    return paths[entityKey as keyof typeof paths] || entityKey;
  };

  const handleEntityClick = (entityKey: string) => {
    const path = getEntityPath(entityKey);

    router.push(`/jobs/${jobId}/generations/${generationId}/${path}`);
  };

  if (!summaryData) {
    return (
      <div className="max-w-4xl mx-auto p-6">
        <Card className="shadow-lg">
          <CardBody>
            <div className="text-center py-8">
              <p className="text-red-600 mb-4">Failed to load summary data</p>
              <Button color="primary" onPress={() => window.location.reload()}>
                {t("retry")}
              </Button>
            </div>
          </CardBody>
        </Card>
      </div>
    );
  }

  return (
    <div className="p-6">
      <div className="h-full w-full">
        <div className="flex flex-col h-full">
          <div className="flex justify-between items-center mb-6">
            <div className="flex flex-col gap-y-2">
              <Heading
                icon={<FileIcon className="text-main-primary" />}
                title={`${job?.name || ""} ${t("summaryTitle")}`}
              />
              <Breadcrumb crumbs={breadcrumbItems} />
            </div>
          </div>

          <Card className="shadow-lg mb-6">
            <CardHeader>
              <h2 className="text-xl font-semibold text-gray-800">
                {t("extractionOverview")}
              </h2>
            </CardHeader>
            <CardBody>
              <div className="space-y-6">
                <div className="flex items-center">
                  <span className="text-gray-600 font-medium w-32">
                    {t("jobName")}:
                  </span>
                  <span className="font-medium text-gray-800">
                    {summaryData?.job_name}
                  </span>
                </div>

                <div className="flex items-center">
                  <span className="text-gray-600 font-medium w-32">
                    {t("extractionDate")}:
                  </span>
                  <span className="text-gray-800">
                    {formatDate(summaryData?.extraction_date)}
                  </span>
                </div>

                <div>
                  <div className="flex items-center mb-3">
                    <span className="text-gray-600 font-medium w-32">
                      {t("sourceFiles")}:
                    </span>
                  </div>
                  <div className="ml-32">
                    {summaryData?.source_files_by_type ? (
                      <div className="space-y-3">
                        {Object.entries(summaryData.source_files_by_type).map(
                          ([type, files]) => {
                            const fileList = files as string[];
                            const displayFiles = showAllFiles
                              ? fileList
                              : fileList.slice(0, 5);

                            return (
                              <div key={type}>
                                <div className="font-medium text-gray-700 mb-1">
                                  {getDrawingTypeLabel(type)} ({fileList.length}
                                  {t("fileCount")})
                                </div>
                                <div className="ml-4 space-y-1">
                                  {displayFiles.map((file, index) => (
                                    <div
                                      key={index}
                                      className="text-sm text-gray-600"
                                    >
                                      • {file}
                                    </div>
                                  ))}
                                </div>
                              </div>
                            );
                          },
                        )}

                        {Object.values(summaryData.source_files_by_type).some(
                          (files) => (files as string[]).length > 5,
                        ) && (
                          <div className="mt-3">
                            {!showAllFiles ? (
                              <button
                                className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                onClick={() => setShowAllFiles(true)}
                              >
                                {t("showAll")}
                              </button>
                            ) : (
                              <button
                                className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                onClick={() => setShowAllFiles(false)}
                              >
                                {t("close")}
                              </button>
                            )}
                          </div>
                        )}
                      </div>
                    ) : (
                      <div className="text-gray-500 text-sm">
                        {t("noFiles")}
                      </div>
                    )}
                  </div>
                </div>

                <div>
                  <div className="flex items-center mb-3">
                    <span className="text-gray-600 font-medium w-32">
                      {t("buildings")}:
                    </span>
                  </div>
                  <div className="ml-32">
                    {summaryData?.buildings &&
                    summaryData.buildings.length > 0 ? (
                      <div className="space-y-1">
                        {summaryData.buildings.map((building, index) => (
                          <div key={index} className="text-sm text-gray-600">
                            • {building}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="text-gray-500 text-sm">
                        {t("noBuildings")}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </CardBody>
          </Card>

          <Card className="shadow-lg mb-6">
            <CardHeader>
              <h2 className="text-xl font-semibold text-gray-800">
                {t("extractionCount")}
              </h2>
            </CardHeader>
            <CardBody>
              <div className="overflow-x-auto">
                <table className="w-full table-auto">
                  <thead>
                    <tr className="border-b border-gray-200">
                      <th className="text-left p-3 font-semibold text-gray-700" />
                      <th className="text-center p-3 font-semibold text-gray-700">
                        {t("design")}
                      </th>
                      <th className="text-center p-3 font-semibold text-gray-700">
                        {t("structure")}
                      </th>
                      <th className="text-center p-3 font-semibold text-gray-700">
                        {t("electrical")}
                      </th>
                      <th className="text-center p-3 font-semibold text-gray-700">
                        {t("mechanical")}
                      </th>
                      <th className="text-center p-3 font-semibold text-gray-700">
                        {t("other")}
                      </th>
                      <th className="text-center p-3 font-semibold text-gray-700 bg-blue-50">
                        {t("total")}
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      { key: "drawings", label: t("drawings") },
                      { key: "table_figures", label: t("figures") },
                      { key: "floors", label: t("floors") },
                      { key: "rooms", label: t("rooms") },
                      { key: "equipments", label: t("equipments") },
                    ].map((entity, index) => {
                      const data = summaryData?.[
                        entity.key as keyof JobSummaryResponseType
                      ] as any;

                      return (
                        <tr
                          key={entity.key}
                          className={`border-b border-gray-100 hover:bg-gray-50 ${
                            index % 2 === 0 ? "bg-white" : "bg-gray-25"
                          }`}
                        >
                          <td className="p-3 font-medium text-gray-800">
                            <button
                              className="text-blue-600 hover:text-blue-800 hover:underline font-medium"
                              onClick={() => handleEntityClick(entity.key)}
                            >
                              {entity.label}
                            </button>
                          </td>
                          <td className="p-3 text-center">
                            {data?.design || 0}
                          </td>
                          <td className="p-3 text-center">
                            {data?.structure || 0}
                          </td>
                          <td className="p-3 text-center">
                            {data?.electrical || 0}
                          </td>
                          <td className="p-3 text-center">
                            {data?.mechanical || 0}
                          </td>
                          <td className="p-3 text-center">
                            {data?.other || 0}
                          </td>
                          <td className="p-3 text-center font-semibold bg-blue-50">
                            {data?.total || 0}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </CardBody>
          </Card>

          <Card className="shadow-lg">
            <CardHeader>
              <h2 className="text-xl font-semibold text-gray-800">
                {t("analysisResultDownload")}
              </h2>
            </CardHeader>
            <CardBody>
              <div className="space-y-4">
                <div className="flex flex-wrap gap-4">
                  <Checkbox
                    classNames={{
                      label: "text-sm font-medium",
                    }}
                    isSelected={isAllSelected}
                    onValueChange={handleAllCheckChange}
                  >
                    {t("all")}
                  </Checkbox>
                  {drawingTypeOptions.map((option) => (
                    <Checkbox
                      key={option.value}
                      classNames={{
                        label: "text-sm",
                      }}
                      isDisabled={isAllSelected}
                      isSelected={selectedDrawingTypes.includes(option.value)}
                      onValueChange={(checked) =>
                        handleDrawingTypeChange(option.value, checked)
                      }
                    >
                      {option.label}
                    </Checkbox>
                  ))}
                </div>
                <div className="flex justify-end">
                  <Button
                    className="bg-green-600 hover:bg-green-700 text-white"
                    isDisabled={!isDownloadEnabled}
                    isLoading={isDownloading}
                    startContent={<Download size={16} />}
                    onPress={handleDownloadExcel}
                  >
                    {isDownloading ? t("downloading") : t("downloadExcel")}
                  </Button>
                </div>
              </div>
            </CardBody>
          </Card>
        </div>
      </div>
    </div>
  );
}

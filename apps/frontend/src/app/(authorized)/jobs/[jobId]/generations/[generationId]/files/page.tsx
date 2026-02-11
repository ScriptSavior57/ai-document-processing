"use client";

import React, { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useTranslation } from "react-i18next";

import { fileService } from "@/lib/services/file-service";
import { FileResponseType } from "@/types/file-types";
import { GenerationStatus } from "@/types/job-types";
import { BuildingExpandResponseType } from "@/types/building-types";
import {
  EditButton,
  DeleteButton,
  PrimaryButton,
} from "@/components/common/button";
import { Breadcrumb } from "@/components/layout/breadcrumb";
import {
  JobFillIcon,
  FolderIcon,
  LoadingIcon,
  ChevronDownIcon,
  ChevronUpIcon,
} from "@/components/icons";
import { Heading } from "@/components/common/heading";
import { jobService } from "@/lib/services/job-service";
import { buildingService } from "@/lib/services/building-service";
import FileRegisterModal from "@/components/modals/create/FileRegisterModal";
import FileEditModal from "@/components/modals/edit/FileEditModal";
import FileDeleteModal from "@/components/modals/delete/FileDeleteModal";
import LoadingIndicator from "@/components/common/loading-indicator";

type CategoryType = {
  key: string;
  title: string;
};

type JobResponseType = {
  id: string;
  name?: string;
  createdAt?: string;
  updatedAt?: string;
  deletedAt?: string | null;
  description?: string | null;
  yearBuilt?: number | null;
  status?: string;
};

interface FilesByType {
  [key: string]: FileResponseType[];
}

interface FilesByBuilding {
  [buildingId: string]: FileResponseType[];
}

export default function FileListPage() {
  const { t } = useTranslation("files");
  const { t: tCommon } = useTranslation("common");
  const { t: tJob } = useTranslation("jobs");

  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId as string;
  const generationId = params.generationId as string;

  const [buildings, setBuildings] = useState<BuildingExpandResponseType[]>([]);
  const [loadingBuildings, setLoadingBuildings] = useState(false);
  const [filesByBuilding, setFilesByBuilding] = useState<FilesByBuilding>({});
  const [loadingFiles, setLoadingFiles] = useState(false);
  const [isRegisterModalOpen, setIsRegisterModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState<CategoryType | null>(
    null,
  );
  const [selectedBuilding, setSelectedBuilding] =
    useState<BuildingExpandResponseType | null>(null);
  const [selectedFile, setSelectedFile] = useState<FileResponseType | null>(
    null,
  );
  const [jobData, setJobData] = useState<JobResponseType | null>(null);
  const [loadingJob, setLoadingJob] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [generationStatus, setGenerationStatus] =
    useState<GenerationStatus | null>(null);
  const [expandedBuildings, setExpandedBuildings] = useState<Set<string>>(
    new Set(),
  );

  const categories: CategoryType[] = [
    { key: "design", title: t("categories.design") },
    { key: "structure", title: t("categories.structure") },
    { key: "electrical", title: t("categories.electrical") },
    { key: "mechanical", title: t("categories.mechanical") },
    { key: "other", title: t("categories.others") },
  ];

  // Fetch job details
  useEffect(() => {
    const fetchJobDetails = async () => {
      if (!jobId || typeof jobId !== "string") return;

      setLoadingJob(true);
      try {
        const [job, status] = await Promise.all([
          jobService.getJob(jobId),
          jobService.getJobGenerationStatus(jobId),
        ]);

        setJobData(job);
        setGenerationStatus(status.status);
      } catch (error) {
        console.error("Failed to fetch job:", error);
        setGenerationStatus("not_generated");
      } finally {
        setLoadingJob(false);
      }
    };

    fetchJobDetails();
  }, [jobId]);

  // Load buildings
  const loadBuildings = async () => {
    if (typeof jobId !== "string") return;

    setLoadingBuildings(true);
    try {
      const response = await buildingService.getBuildings(
        1,
        1000,
        true,
        false,
        undefined,
        undefined,
        jobId,
      );

      setBuildings(response.items || []);

      // Auto-expand first building
      if (response.items && response.items.length > 0) {
        setExpandedBuildings(new Set([response.items[0].id]));
      }
    } catch (error) {
      console.error("Failed to load buildings:", error);
      setBuildings([]);
    } finally {
      setLoadingBuildings(false);
    }
  };

  // Load files for a specific building
  const loadFilesForBuilding = async (buildingId: string) => {
    try {
      const response = await fileService.getFiles(1, 1000, "", buildingId);

      setFilesByBuilding((prev) => ({
        ...prev,
        [buildingId]: response.items || [],
      }));
    } catch (error) {
      console.error(`Failed to load files for building ${buildingId}:`, error);
      setFilesByBuilding((prev) => ({
        ...prev,
        [buildingId]: [],
      }));
    }
  };

  // Load all files for all buildings
  const loadAllFiles = async () => {
    if (buildings.length === 0) return;

    setLoadingFiles(true);
    try {
      await Promise.all(
        buildings.map((building) => loadFilesForBuilding(building.id)),
      );
    } finally {
      setLoadingFiles(false);
    }
  };

  useEffect(() => {
    loadBuildings();
  }, [jobId]);

  useEffect(() => {
    if (buildings.length > 0) {
      loadAllFiles();
    }
  }, [buildings]);

  // Dynamic breadcrumb configuration
  const dynamicBreadcrumbs = (jobName: string) => [
    { title: tJob("jobManagement"), path: "/" },
    { title: jobName, path: `/jobs/${jobId}/generations/${generationId}` },
    {
      title: t("fileManagement"),
      path: `/jobs/${jobId}/generations/${generationId}/files`,
    },
  ];

  // Use real job name if available, otherwise use placeholder
  const jobName = jobData?.name || `Job ${jobId}`;
  const breadcrumbItems = dynamicBreadcrumbs(jobName);

  // Group files by type for a specific building
  const groupFilesByType = (files: FileResponseType[]): FilesByType => {
    const grouped: FilesByType = {};

    // Initialize all categories with empty arrays
    categories.forEach((category) => {
      grouped[category.key] = [];
    });

    // Group existing files by type
    files.forEach((file: FileResponseType) => {
      const type = file.type || "other";

      if (grouped[type]) {
        grouped[type].push(file);
      } else {
        grouped["other"].push(file);
      }
    });

    return grouped;
  };

  const handleUploadClick = (
    category: CategoryType,
    building: BuildingExpandResponseType,
  ) => {
    setSelectedCategory(category);
    setSelectedBuilding(building);
    setIsRegisterModalOpen(true);
  };

  const toggleBuilding = (buildingId: string) => {
    setExpandedBuildings((prev) => {
      const newSet = new Set(prev);

      if (newSet.has(buildingId)) {
        newSet.delete(buildingId);
      } else {
        newSet.add(buildingId);
      }

      return newSet;
    });
  };

  const handleRegisterModalClose = () => {
    setIsRegisterModalOpen(false);
    setSelectedCategory(null);
    setSelectedBuilding(null);
  };

  const handleRegisterSuccess = () => {
    if (selectedBuilding) {
      // Small delay to ensure backend transaction is committed
      setTimeout(() => {
        loadFilesForBuilding(selectedBuilding.id);
      }, 500);
    }
  };

  const handleEditClick = (file: FileResponseType) => {
    setSelectedFile(file);
    setIsEditModalOpen(true);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
    setSelectedFile(null);
  };

  const handleEditSuccess = () => {
    loadAllFiles();
  };

  const handleDeleteClick = (file: FileResponseType) => {
    setSelectedFile(file);
    setIsDeleteModalOpen(true);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
    setSelectedFile(null);
  };

  const handleDeleteSuccess = () => {
    loadAllFiles();
  };

  return (
    <>
      {isUploading && (
        <div className="fixed inset-0 z-[9999] flex flex-col items-center justify-center bg-black/50 backdrop-blur-sm">
          <LoadingIcon className="h-10 w-10 animate-spin text-white" />
          <p className="mt-4 text-lg font-semibold text-white">
            {tCommon("loading")}...
          </p>
        </div>
      )}
      <div className="p-6">
        <div className="h-full w-full">
          <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-6">
              <div className="flex flex-col gap-y-2">
                <Heading
                  icon={<JobFillIcon className="text-main-primary" />}
                  title={loadingJob ? tCommon("loading") : t("fileManagement")}
                />
                <Breadcrumb crumbs={breadcrumbItems} />
              </div>
              <div className="flex flex-col sm:flex-row gap-2 w-full sm:w-auto">
                <PrimaryButton
                  className="w-full sm:w-auto"
                  disabled={
                    Object.values(filesByBuilding).flat().length === 0 ||
                    generationStatus === "success" ||
                    generationStatus === "running"
                  }
                  onClick={() =>
                    router.push(
                      `/jobs/${jobId}/generations/${generationId}/analyze`,
                    )
                  }
                >
                  {t("startDiagramLoading")}
                </PrimaryButton>
              </div>
            </div>

            {/* Loading State */}
            {loadingBuildings || loadingFiles ? (
              <div className="flex justify-center items-center py-20">
                <div className="flex flex-col items-center space-y-4">
                  <LoadingIndicator size="lg" />
                  <div className="text-gray-500">{tCommon("loading")}</div>
                </div>
              </div>
            ) : buildings.length === 0 ? (
              <div className="text-center py-20 text-text-grey">
                <p>{t("noBuildings")}</p>
              </div>
            ) : (
              /* Buildings with File Categories */
              <div className="space-y-4">
                {buildings.map((building) => {
                  const isExpanded = expandedBuildings.has(building.id);
                  const buildingFiles = filesByBuilding[building.id] || [];
                  const filesByType = groupFilesByType(buildingFiles);

                  return (
                    <div
                      key={building.id}
                      className="bg-background-white rounded-lg shadow-md border border-gray-200"
                    >
                      {/* Building Header */}
                      <div
                        className="flex items-center justify-between p-4 cursor-pointer hover:bg-gray-50 transition-colors"
                        role="button"
                        tabIndex={0}
                        onClick={() => toggleBuilding(building.id)}
                        onKeyDown={(e) => {
                          if (e.key === "Enter" || e.key === " ") {
                            e.preventDefault();
                            toggleBuilding(building.id);
                          }
                        }}
                      >
                        <div className="flex items-center gap-3">
                          <FolderIcon className="text-main-primary" size={28} />
                          <h2 className="text-xl font-bold text-primary-800">
                            {building.name}
                          </h2>
                        </div>
                        {isExpanded ? (
                          <ChevronUpIcon className="text-gray-600" size={24} />
                        ) : (
                          <ChevronDownIcon
                            className="text-gray-600"
                            size={24}
                          />
                        )}
                      </div>

                      {/* Building Content */}
                      {isExpanded && (
                        <div className="border-t border-gray-200 p-4">
                          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                            <div className="flex flex-col gap-6">
                              {categories.slice(0, 3).map((category) => {
                                const categoryFiles =
                                  filesByType[category.key] || [];

                                return (
                                  <div
                                    key={category.key}
                                    className="bg-gray-50 rounded-lg border border-gray-200"
                                  >
                                    {/* Category Header */}
                                    <div className="bg-primary-50 px-4 py-3 border-b border-gray-200">
                                      <div className="flex items-center justify-between">
                                        <h3 className="text-base font-semibold text-primary-800 flex items-center gap-2">
                                          <FolderIcon
                                            className="text-main-primary"
                                            size={20}
                                          />
                                          {category.title}
                                        </h3>
                                        <PrimaryButton
                                          onClick={() =>
                                            handleUploadClick(
                                              category,
                                              building,
                                            )
                                          }
                                        >
                                          {t("modal.fileUpload")}
                                        </PrimaryButton>
                                      </div>
                                    </div>

                                    {/* Files List */}
                                    <div className="p-3">
                                      {categoryFiles.length === 0 ? (
                                        <div className="text-center py-6 text-text-grey text-sm">
                                          {t("empty")}
                                        </div>
                                      ) : (
                                        <div className="space-y-2">
                                          {categoryFiles.map((file) => (
                                            <div
                                              key={file.id}
                                              className="flex items-center justify-between p-2 bg-white rounded hover:bg-gray-100 transition-colors"
                                            >
                                              <div className="flex-1 min-w-0">
                                                <div className="font-medium text-primary-700 truncate text-sm">
                                                  {file.fileName}
                                                </div>
                                                {file.createdAt && (
                                                  <div className="text-xs text-text-grey mt-1">
                                                    {new Date(
                                                      file.createdAt,
                                                    ).toLocaleDateString()}
                                                  </div>
                                                )}
                                              </div>
                                              <div className="flex items-center gap-1 ml-2">
                                                <EditButton
                                                  onClick={() =>
                                                    handleEditClick(file)
                                                  }
                                                />
                                                <DeleteButton
                                                  onClick={() =>
                                                    handleDeleteClick(file)
                                                  }
                                                />
                                              </div>
                                            </div>
                                          ))}
                                        </div>
                                      )}
                                    </div>
                                  </div>
                                );
                              })}
                            </div>
                            <div className="flex flex-col gap-6">
                              {categories.slice(3).map((category) => {
                                const categoryFiles =
                                  filesByType[category.key] || [];

                                return (
                                  <div
                                    key={category.key}
                                    className="bg-gray-50 rounded-lg border border-gray-200"
                                  >
                                    {/* Category Header */}
                                    <div className="bg-primary-50 px-4 py-3 border-b border-gray-200">
                                      <div className="flex items-center justify-between">
                                        <h3 className="text-base font-semibold text-primary-800 flex items-center gap-2">
                                          <FolderIcon
                                            className="text-main-primary"
                                            size={20}
                                          />
                                          {category.title}
                                        </h3>
                                        <PrimaryButton
                                          onClick={() =>
                                            handleUploadClick(
                                              category,
                                              building,
                                            )
                                          }
                                        >
                                          {t("modal.fileUpload")}
                                        </PrimaryButton>
                                      </div>
                                    </div>

                                    {/* Files List */}
                                    <div className="p-3">
                                      {categoryFiles.length === 0 ? (
                                        <div className="text-center py-6 text-text-grey text-sm">
                                          {t("empty")}
                                        </div>
                                      ) : (
                                        <div className="space-y-2">
                                          {categoryFiles.map((file) => (
                                            <div
                                              key={file.id}
                                              className="flex items-center justify-between p-2 bg-white rounded hover:bg-gray-100 transition-colors"
                                            >
                                              <div className="flex-1 min-w-0">
                                                <div className="font-medium text-primary-700 truncate text-sm">
                                                  {file.fileName}
                                                </div>
                                                {file.createdAt && (
                                                  <div className="text-xs text-text-grey mt-1">
                                                    {new Date(
                                                      file.createdAt,
                                                    ).toLocaleDateString()}
                                                  </div>
                                                )}
                                              </div>
                                              <div className="flex items-center gap-1 ml-2">
                                                <EditButton
                                                  onClick={() =>
                                                    handleEditClick(file)
                                                  }
                                                />
                                                <DeleteButton
                                                  onClick={() =>
                                                    handleDeleteClick(file)
                                                  }
                                                />
                                              </div>
                                            </div>
                                          ))}
                                        </div>
                                      )}
                                    </div>
                                  </div>
                                );
                              })}
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>

        {/* Modals */}
        {isRegisterModalOpen && selectedCategory && selectedBuilding && (
          <FileRegisterModal
            buildingId={selectedBuilding.id}
            buildings={buildings}
            defaultCategory={selectedCategory.key}
            isOpen={isRegisterModalOpen}
            jobId={jobId}
            onClose={handleRegisterModalClose}
            onSuccess={handleRegisterSuccess}
            onUploadFinish={() => setIsUploading(false)}
            onUploadStart={() => setIsUploading(true)}
          />
        )}

        {isEditModalOpen && selectedFile && (
          <FileEditModal
            file={selectedFile}
            isOpen={isEditModalOpen}
            onClose={handleEditModalClose}
            onSuccess={handleEditSuccess}
            onUploadFinish={() => setIsUploading(false)}
            onUploadStart={() => setIsUploading(true)}
          />
        )}

        {isDeleteModalOpen && selectedFile && (
          <FileDeleteModal
            file={selectedFile}
            isOpen={isDeleteModalOpen}
            onClose={handleDeleteModalClose}
            onSuccess={handleDeleteSuccess}
          />
        )}
      </div>
    </>
  );
}

"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  Modal,
  ModalContent,
  ModalHeader,
  ModalBody,
  Form,
  addToast,
} from "@heroui/react";
import { useTranslation } from "react-i18next";
import { useDropzone } from "react-dropzone";

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { fileService } from "@/lib/services/file-service";
import LoadingScreen from "@/components/common/loading-screen";
import {
  DocumentUploadFillIcon,
  UploadIcon,
  TrashIcon,
} from "@/components/icons";
import { CustomSelect } from "@/components/common/custom-heroui/custom-select";
import { BuildingExpandResponseType } from "@/types/building-types";

interface FileRegisterModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  onUploadStart?: () => void;
  onUploadFinish?: () => void;
  buildingId: string;
  buildings: BuildingExpandResponseType[];
  defaultCategory?: string;
  jobId?: string;
}

export default function FileRegisterModal({
  isOpen,
  onClose,
  onSuccess,
  onUploadStart,
  onUploadFinish,
  buildingId,
  buildings,
  defaultCategory,
  jobId,
}: FileRegisterModalProps) {
  const { t } = useTranslation("files");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [selectedBuildingId, setSelectedBuildingId] = useState("");
  const [diagramTitle, setDiagramTitle] = useState("");
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const categories = [
    { key: "design", label: t("categories.design"), value: "design" },
    { key: "structure", label: t("categories.structure"), value: "structure" },
    {
      key: "electrical",
      label: t("categories.electrical"),
      value: "electrical",
    },
    {
      key: "mechanical",
      label: t("categories.mechanical"),
      value: "mechanical",
    },
    { key: "other", label: t("categories.others"), value: "other" },
  ];

  useEffect(() => {
    if (isOpen) {
      setSelectedBuildingId(buildingId);
      setDiagramTitle(defaultCategory || "");
    }
  }, [isOpen, buildingId, defaultCategory]);

  const resetForm = () => {
    setSelectedBuildingId(buildingId);
    setDiagramTitle(defaultCategory || "");
    setSelectedFiles([]);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const onDrop = (acceptedFiles: File[]) => {
    // Validate that only PDF files are accepted
    const pdfFiles = acceptedFiles.filter(
      (file) => file.type === "application/pdf",
    );
    const nonPdfFiles = acceptedFiles.filter(
      (file) => file.type !== "application/pdf",
    );

    if (nonPdfFiles.length > 0) {
      addToast({
        timeout: 4000,
        title: tCommon("error"),
        description: t("modal.onlyPdfAllowed"),
        color: "danger",
      });
    }

    if (pdfFiles.length > 0) {
      setSelectedFiles((prev) => [...prev, ...pdfFiles]);
    }
  };

  const { getRootProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
    },
    noClick: true,
    noKeyboard: true,
  });

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (event.target.files) {
      const filesArray = Array.from(event.target.files);

      // Validate that only PDF files are accepted
      const pdfFiles = filesArray.filter(
        (file) => file.type === "application/pdf",
      );
      const nonPdfFiles = filesArray.filter(
        (file) => file.type !== "application/pdf",
      );

      if (nonPdfFiles.length > 0) {
        addToast({
          timeout: 4000,
          title: tCommon("error"),
          description: t("modal.onlyPdfAllowed"),
          color: "danger",
        });
      }

      if (pdfFiles.length > 0) {
        setSelectedFiles((prev) => [...prev, ...pdfFiles]);
      }
    }
  };

  const removeFile = (index: number) => {
    setSelectedFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!selectedBuildingId) {
      addToast({
        timeout: 3000,
        title: tCommon("error"),
        description: t("modal.selectBuilding"),
        color: "danger",
      });

      return;
    }

    if (!diagramTitle.trim()) {
      addToast({
        timeout: 3000,
        title: tCommon("error"),
        description: t("modal.selectDiagramTitle"),
        color: "danger",
      });

      return;
    }

    if (selectedFiles.length === 0) {
      addToast({
        timeout: 3000,
        title: tCommon("error"),
        description: tCommon("pleaseSelectAtLeastOneFile"),
        color: "danger",
      });

      return;
    }

    // Show fullscreen loading
    setIsUploading(true);
    setIsLoading(true);
    onUploadStart?.();

    try {
      await fileService.uploadFiles(
        selectedFiles,
        selectedBuildingId,
        diagramTitle,
        jobId,
      );

      // Success message
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("uploadSuccess"),
        color: "success",
      });

      // Call onSuccess BEFORE closing to ensure file list refreshes
      onSuccess?.();

      setTimeout(() => {
        resetForm();
        onClose();
      }, 100);
    } catch (error: any) {
      // Error message
      addToast({
        timeout: 4000,
        title: t("uploadFailed"),
        description: error.response?.data?.message || t("uploadFailed"),
        color: "danger",
      });
    } finally {
      // Hide loading screen
      setIsUploading(false);
      setIsLoading(false);
      onUploadFinish?.();
    }
  };

  return (
    <>
      <Modal isOpen={isOpen} placement="center" size="lg" onClose={handleClose}>
        <ModalContent>
          <ModalHeader className="flex items-center justify-start gap-1">
            <DocumentUploadFillIcon size={36} />
            {t("modal.fileUpload")}
          </ModalHeader>
          <ModalBody>
            <Form onSubmit={handleSubmit}>
              <CustomSelect
                required
                className="mb-4 w-full"
                label={t("modal.buildingLabel")}
                options={buildings.map((building) => ({
                  key: building.id,
                  label: building.name || building.id,
                  value: building.id,
                }))}
                placeholder={t("modal.selectBuilding")}
                value={selectedBuildingId}
                onSelectionChange={(value) => setSelectedBuildingId(value)}
              />

              <CustomSelect
                required
                className="mb-6 w-full"
                label={t("modal.diagramTitle")}
                options={categories}
                placeholder={t("modal.selectDiagramTitle")}
                value={diagramTitle}
                onSelectionChange={(value) => setDiagramTitle(value)}
              />

              {/* Drag & Drop Area */}
              <div
                {...getRootProps()}
                className={`
                  w-full border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all duration-200 mb-6
                  ${
                    isDragActive
                      ? "border-primary-500 bg-primary-50"
                      : "border-gray-300 bg-gray-50 hover:border-primary-400 hover:bg-primary-25"
                  }
                `}
              >
                <input
                  ref={fileInputRef}
                  multiple
                  accept=".pdf"
                  className="hidden"
                  type="file"
                  onChange={handleFileSelect}
                />
                <div className="flex flex-col items-center gap-4">
                  <UploadIcon className="text-primary-500" />
                  <div className="text-gray-600">
                    <div className="whitespace-pre-line">
                      {t("modal.dragAndDrop")}
                    </div>
                    <button
                      className="inline-block mt-2 px-4 py-2 text-primary-600 border border-primary-600 rounded hover:bg-primary-50 transition-colors"
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        fileInputRef.current?.click();
                      }}
                    >
                      {t("modal.selectFile")}
                    </button>
                  </div>
                </div>
              </div>

              {/* Selected Files */}
              {selectedFiles.length > 0 && (
                <div className="mb-6 w-full">
                  <div className="text-sm font-medium text-gray-700 mb-3">
                    {t("modal.selectedFiles")}
                  </div>
                  <div className="space-y-2">
                    {selectedFiles.map((file, index) => (
                      <div
                        key={index}
                        className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                      >
                        <div className="flex items-center gap-3">
                          <DocumentUploadFillIcon
                            className="text-primary-600"
                            size={20}
                          />
                          <div>
                            <div className="font-medium text-gray-900">
                              {file.name}
                            </div>
                            <div className="text-sm text-gray-500">
                              {(file.size / 1024 / 1024).toFixed(2)} MB
                            </div>
                          </div>
                        </div>
                        <button
                          className="p-1 text-red-500 hover:text-red-700 transition-colors"
                          type="button"
                          onClick={() => removeFile(index)}
                        >
                          <TrashIcon size={20} />
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="w-full flex justify-end gap-4 my-4">
                <PrimaryButton
                  disabled={
                    isLoading ||
                    !selectedBuildingId ||
                    !diagramTitle ||
                    selectedFiles.length === 0
                  }
                  type="submit"
                >
                  {t("modal.upload")}
                </PrimaryButton>
                <TertiaryButton disabled={isLoading} onClick={handleClose}>
                  {tCommon("cancel")}
                </TertiaryButton>
              </div>
            </Form>
          </ModalBody>
        </ModalContent>
      </Modal>

      {/* Fullscreen Loading */}
      <LoadingScreen
        description={t("loading.uploadDescription")}
        isOpen={isUploading}
        title={t("loading.uploadTitle")}
      />
    </>
  );
}

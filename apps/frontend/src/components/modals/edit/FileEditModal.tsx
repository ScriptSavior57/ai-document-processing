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

import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { fileService } from "@/lib/services/file-service";
import LoadingScreen from "@/components/common/loading-screen";
import { DocumentUploadFillIcon, TrashIcon } from "@/components/icons";
import { FileResponseType } from "@/types/file-types";
import { CustomSelect } from "@/components/common/custom-heroui/custom-select";

interface FileEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  onUploadStart?: () => void;
  onUploadFinish?: () => void;
  file: FileResponseType | null;
}

export default function FileEditModal({
  isOpen,
  onClose,
  onSuccess,
  onUploadStart,
  onUploadFinish,
  file,
}: FileEditModalProps) {
  const { t } = useTranslation("files");
  const { t: tCommon } = useTranslation("common");

  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [diagramTitle, setDiagramTitle] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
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
    if (file && isOpen) {
      setDiagramTitle(file.type || "");
      setSelectedFile(null);
    }
  }, [file, isOpen]);

  const resetForm = () => {
    setDiagramTitle("");
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (event.target.files && event.target.files[0]) {
      const file = event.target.files[0];

      // Validate that only PDF files are accepted
      if (file.type !== "application/pdf") {
        addToast({
          timeout: 4000,
          title: tCommon("error"),
          description: t("modal.onlyPdfAllowed"),
          color: "danger",
        });

        // Clear the file input
        if (fileInputRef.current) {
          fileInputRef.current.value = "";
        }

        return;
      }

      setSelectedFile(file);
    }
  };

  const removeSelectedFile = () => {
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!file || !file.id) return;

    if (!diagramTitle.trim()) {
      addToast({
        timeout: 3000,
        title: tCommon("error"),
        description: t("modal.selectDiagramTitle"),
        color: "danger",
      });

      return;
    }

    // Show fullscreen loading
    setIsUploading(true);
    setIsLoading(true);
    onUploadStart?.();

    try {
      // Update file metadata
      await fileService.updateFileMetadata(file.id, {
        type: diagramTitle,
      });

      // If a new file is selected, update the file content
      if (selectedFile) {
        await fileService.updateFile(file.id, selectedFile);
      }

      // Success message
      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("updateSuccess"),
        color: "success",
      });

      // Call onSuccess BEFORE closing to ensure file list refreshes
      onSuccess?.();
      resetForm();
      onClose();
    } catch (error: any) {
      // Error message
      addToast({
        timeout: 4000,
        title: t("updateFailed"),
        description: error.response?.data?.message || t("updateFailed"),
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
            {t("modal.fileEdit")}
          </ModalHeader>
          <ModalBody>
            <Form onSubmit={handleSubmit}>
              <CustomSelect
                required
                className="mb-6 w-full"
                label={t("modal.diagramTitle")}
                options={categories}
                placeholder={t("modal.selectDiagramTitle")}
                value={diagramTitle}
                onSelectionChange={(value) => setDiagramTitle(value)}
              />

              {/* Current File Information */}
              {file && (
                <div className="mb-6">
                  <div className="text-sm font-medium text-gray-700 mb-3">
                    {t("modal.currentFile")}
                  </div>
                  <div className="border border-gray-200 rounded-lg p-4 bg-gray-50">
                    <div className="flex items-center gap-3">
                      <DocumentUploadFillIcon
                        className="text-primary-600"
                        size={20}
                      />
                      <div>
                        <div className="font-medium text-gray-900">
                          {file.fileName || "Unknown file"}
                        </div>
                        <div className="text-sm text-gray-500">
                          {file.createdAt
                            ? new Date(file.createdAt).toLocaleDateString()
                            : "Date unknown"}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* File Replacement Section */}
              <div className="w-full mb-6">
                <div className="text-sm font-medium text-gray-700 mb-3">
                  {t("modal.replaceFile")}
                </div>
                <div className="border border-gray-300 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-2 text-gray-600">
                      <span>{t("modal.chooseFiles")}</span>
                      <span>
                        {selectedFile
                          ? selectedFile.name
                          : t("modal.noFileChosen")}
                      </span>
                    </div>
                    {selectedFile && (
                      <button
                        className="p-1 text-red-500 hover:text-red-700 transition-colors"
                        type="button"
                        onClick={removeSelectedFile}
                      >
                        <TrashIcon size={16} />
                      </button>
                    )}
                  </div>

                  <input
                    ref={fileInputRef}
                    accept=".pdf"
                    className="hidden"
                    type="file"
                    onChange={handleFileSelect}
                  />

                  <button
                    className="px-4 py-2 text-primary-600 border border-primary-600 rounded hover:bg-primary-50 transition-colors"
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    {t("modal.selectFile")}
                  </button>
                </div>
              </div>

              <div className="w-full flex justify-end gap-4 my-4">
                <PrimaryButton disabled={isLoading} type="submit">
                  {t("modal.change")}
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

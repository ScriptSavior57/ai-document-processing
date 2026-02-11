"use client";

import type { TableFigureCreateRequestType } from "@/types/table-figure-types";

import React, { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { addToast } from "@heroui/react";

import EditModal from "../../common/edit-modal";

import { tableFigureService } from "@/lib/services/table-figure-service";
import { ListAltAddIcon } from "@/components/icons";
import { PrimaryButton, TertiaryButton } from "@/components/common/button";
import { CustomInput } from "@/components/common/custom-heroui/custom-input";
import { CustomSelect } from "@/components/common/custom-heroui/custom-select";
import { CustomTextarea } from "@/components/common/custom-heroui/custom-textarea";
import { Heading } from "@/components/common/heading";

interface TableFigureRegisterModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
  jobId: string;
}

export default function TableFigureRegisterModal({
  isOpen,
  onClose,
  onSuccess,
  jobId,
}: TableFigureRegisterModalProps) {
  const { t } = useTranslation("figures");
  const { t: tCommon } = useTranslation("common");
  const [isLoading, setIsLoading] = useState(false);
  const [name, setName] = useState("");
  const [type, setType] = useState("");
  const [columns, setColumns] = useState("");
  const [columnWithCode, setColumnWithCode] = useState("");
  const [records, setRecords] = useState("");

  useEffect(() => {
    resetForm();
  }, [isOpen]);

  const resetForm = () => {
    setName("");
    setType("");
    setColumns("");
    setColumnWithCode("");
    setRecords("");
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    // Parse columns from comma-separated input
    const parsedColumns = columns.trim()
      ? columns
          .split(",")
          .map((col: string) => col.trim())
          .filter(Boolean)
      : null;

    // Parse records from JSON-like input
    let parsedRecords = null;

    if (records.trim()) {
      try {
        // Expected format: ["value1,value2,value3", "value4,value5,value6"]
        const recordLines = records
          .split("\n")
          .filter((line: string) => line.trim());

        parsedRecords = recordLines.map((line: string) => ({
          cells: line.split(",").map((cell: string) => cell.trim()),
        }));
      } catch {
        // If parsing fails, create simple records
        parsedRecords = records
          .split("\n")
          .filter((line: string) => line.trim())
          .map((line: string) => ({
            cells: line.split(",").map((cell: string) => cell.trim()),
          }));
      }
    }

    const tableFigurePayload: TableFigureCreateRequestType = {
      name,
      columns: parsedColumns,
      columnWithCode: columnWithCode || null,
      records: parsedRecords,
      jobId: jobId,
    };

    try {
      await tableFigureService.createTableFigure(tableFigurePayload);

      addToast({
        timeout: 2000,
        title: tCommon("success"),
        description: t("createSuccess"),
        color: "success",
      });
      resetForm();
      onClose();
      onSuccess?.();
    } catch (error: any) {
      let errorMessage = t("failedToCreate");

      if (error.response) {
        if (error.response.status === 401) {
          errorMessage = t("authenticationFailedCreate");
        } else if (error.response.status === 403) {
          errorMessage = t("permissionDeniedCreate");
        } else if (error.response.status === 400) {
          const responseData = error.response.data;

          if (responseData?.message) {
            errorMessage = responseData.message;
          } else if (
            responseData?.errors &&
            Array.isArray(responseData.errors) &&
            responseData.errors.length > 0
          ) {
            errorMessage = responseData.errors
              .map((err: any) => err.message || err)
              .join(", ");
          } else if (typeof responseData === "string") {
            errorMessage = responseData;
          }
        } else if (error.response.status === 409) {
          errorMessage = t("tableFigureExists");
        }
      } else if (error.request) {
        errorMessage = tCommon("networkError");
      }

      addToast({
        timeout: 4000,
        title: t("createFailed"),
        description: errorMessage,
        color: "danger",
      });
    } finally {
      setIsLoading(false);
    }
  };

  // Generate column options from parsed columns for column_with_code selection
  const columnOptions = columns.trim()
    ? columns
        .split(",")
        .map((col: string) => {
          const trimmedCol = col.trim();

          return {
            key: trimmedCol,
            label: trimmedCol,
            value: trimmedCol,
          };
        })
        .filter((col: any) => col.key)
    : [];

  // Generate FIGURE_TYPES with translations
  const tableFigureTypeOptions = [
    { key: "equipment", label: t("types.equipment"), value: "equipment" },
    { key: "diagram", label: t("types.diagram"), value: "diagram" },
    { key: "other", label: t("types.other"), value: "other" },
  ];

  return (
    <EditModal open={isOpen} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={
          <ListAltAddIcon className="text-main-primary fill-main-primary" />
        }
        title={t("tableFigureRegister")}
      />
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder={t("enterTableFigureName")}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <CustomSelect
            className="w-full"
            label={tCommon("type")}
            options={tableFigureTypeOptions}
            placeholder={t("selectTableFigureType")}
            value={type}
            onSelectionChange={setType}
          />
          <CustomInput
            className="w-full"
            label={t("columns")}
            placeholder={t("enterColumns")}
            value={columns}
            onChange={(e) => setColumns(e.target.value)}
          />
          {columnOptions.length > 0 && (
            <CustomSelect
              className="w-full"
              label={t("columnWithCode")}
              options={columnOptions}
              placeholder={t("selectColumnWithCode")}
              value={columnWithCode}
              onSelectionChange={setColumnWithCode}
            />
          )}
          <CustomTextarea
            label={t("records")}
            placeholder={t("enterRecords")}
            rows={4}
            value={records}
            onChange={(e) => setRecords(e.target.value)}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isLoading} type="submit">
            {t("createTableFigure")}
          </PrimaryButton>
          <TertiaryButton
            disabled={isLoading}
            type="button"
            onClick={handleClose}
          >
            {tCommon("cancel")}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

"use client";

import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import { tableFigureService } from "@/lib/services/table-figure-service";
import { downloadService } from "@/lib/services/download-service";
import {
  TableFigureExpandedResponseType,
  getExtractedTableTypeLabel,
} from "@/types/table-figure-types";
import { EditButton, DeleteButton } from "@/components/common/button";
import { FileIcon } from "@/components/icons";
import LoadingIndicator from "@/components/common/loading-indicator";
import TableFigureEditModal from "@/components/modals/edit/TableFigureEditModal";
import TableFigureDeleteModal from "@/components/modals/delete/TableFigureDeleteModal";

// Define the table figure record structure
interface TableFigureCell {
  id: string;
  text: string;
}
interface TableFigureRecord {
  id: string;
  cells: TableFigureCell[];
}

interface TableFigureHalfPaneProps {
  tableFigureId: string;
  jobId: string;
  generationId: string;
  onClose: () => void;
}

export const TableFigureHalfPane: React.FC<TableFigureHalfPaneProps> = ({
  tableFigureId,
  jobId,
  generationId: _generationId,
  onClose,
}) => {
  const { t } = useTranslation("figures");
  const { t: tCommon } = useTranslation("common");

  const [tableFigureData, setTableFigureData] =
    useState<TableFigureExpandedResponseType>({
      id: "",
      name: "",
      extractedType: "",
      uploadedDrawingType: "",
      createdAt: "",
      updatedAt: "",
      deletedAt: "",
      columns: null,
      columnWithCode: null,
      records: null,
      jobId: "",
    });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [previewLoading, setPreviewLoading] = useState(true);
  const [imageSrc, setImageSrc] = useState("");
  const [isTableFigureTableExpanded, setIsTableFigureTableExpanded] =
    useState(false);
  const [zoom, setZoom] = useState(100); // Zoom percentage
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);

  // Fetch table figure data
  useEffect(() => {
    const fetchData = async () => {
      if (!tableFigureId || !jobId) return;

      setLoading(true);
      setPreviewLoading(true);
      setImageSrc("");

      try {
        const tableFigure =
          await tableFigureService.getTableFigure(tableFigureId);

        setTableFigureData(tableFigure);
      } catch (err: any) {
        console.error("Failed to fetch table figure details:", err);
        setError(err.message || "Failed to load table figure details");
        setImageSrc("");
        setPreviewLoading(false);
      } finally {
        setLoading(false);
      }
    };

    fetchData();

    return () => {
      if (imageSrc && imageSrc.startsWith("blob:")) {
        URL.revokeObjectURL(imageSrc);
      }
    };
  }, [tableFigureId, jobId]);

  // Fetch image
  useEffect(() => {
    const fetchImage = async () => {
      if (loading || !jobId || !tableFigureId) return;

      setPreviewLoading(true);
      try {
        const thumbnailPath = `${jobId}/extracted/figures/thumbnails/${tableFigureId}.png`;
        const blob = await downloadService.getThumbnailBlob(thumbnailPath);
        const blobUrl = URL.createObjectURL(blob);

        setImageSrc(blobUrl);

        const img = new Image();

        img.src = blobUrl;
      } catch (err) {
        console.error("Failed to load table figure image:", err);
        setImageSrc("");
      } finally {
        setPreviewLoading(false);
      }
    };

    fetchImage();

    return () => {
      if (imageSrc && imageSrc.startsWith("blob:")) {
        URL.revokeObjectURL(imageSrc);
      }
    };
  }, [loading, tableFigureId, jobId]);

  const getTypeDisplay = (type: string | null | undefined): string => {
    return getExtractedTableTypeLabel(type, t);
  };

  const handleEditClick = () => {
    setIsEditModalOpen(true);
  };

  const handleEditModalClose = () => {
    setIsEditModalOpen(false);
  };

  const handleEditSuccess = () => {
    // Refresh table figure data
    const fetchUpdatedTableFigure = async () => {
      if (!tableFigureId) return;

      try {
        const updatedTableFigure =
          await tableFigureService.getTableFigure(tableFigureId);

        setTableFigureData(updatedTableFigure);
      } catch (error) {
        console.error("Error refreshing table figure data:", error);
      }
    };

    fetchUpdatedTableFigure();
  };

  const handleDeleteClick = () => {
    setIsDeleteModalOpen(true);
  };

  const handleDeleteModalClose = () => {
    setIsDeleteModalOpen(false);
  };

  const handleDeleteSuccess = () => {
    onClose(); // Close the half-pane after successful deletion
  };

  // Function to translate column names
  const translateColumnName = (columnName: string): string => {
    // Try to get translation from columnNames, fallback to original name
    const translationKey = `columnNames.${columnName}`;
    const translated = t(translationKey, { defaultValue: columnName });

    // If translation key is returned as-is, it means no translation exists
    return translated === translationKey ? columnName : translated;
  };

  // Render table figure table based on columns and records
  const renderTableFigureTable = () => {
    if (
      !tableFigureData.columns ||
      !tableFigureData.records ||
      tableFigureData.records.length === 0
    ) {
      return (
        <div className="text-center py-8 text-gray-500">
          {t("noTableDataAvailable")}
        </div>
      );
    }

    const columns = tableFigureData.columns as string[];

    if (columns.length === 0) {
      return (
        <div className="text-center py-8 text-gray-500">
          {t("noTableDataAvailable")}
        </div>
      );
    }

    return (
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="bg-gray-100">
              {columns.map((column, index) => (
                <th
                  key={index}
                  className="px-4 py-3 text-left text-sm font-semibold text-gray-700"
                >
                  {translateColumnName(column)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {tableFigureData.records?.map(
              (record: unknown, rowIndex: number) => {
                const tableFigureRecord = record as TableFigureRecord;

                return (
                  <tr key={rowIndex} className="hover:bg-gray-50">
                    {tableFigureRecord.cells.map(
                      (cell: any, cellIndex: number) => {
                        const cellContent =
                          typeof cell === "string"
                            ? cell
                            : cell?.text !== undefined
                              ? cell.text
                              : "";

                        return (
                          <td
                            key={cellIndex}
                            className="px-4 py-3 text-sm text-gray-900"
                            title={cell?.id || ""}
                          >
                            {cellContent}
                          </td>
                        );
                      },
                    )}
                  </tr>
                );
              },
            )}
          </tbody>
        </table>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4">
          <LoadingIndicator size="lg" />
          <div className="text-gray-500">{tCommon("loading")}</div>
        </div>
      </div>
    );
  }

  if (error || !tableFigureData) {
    return (
      <div className="h-full flex flex-col items-center justify-center space-y-4">
        <div className="text-danger text-center">
          <h2 className="text-xl font-semibold">{t("tableFigureNotFound")}</h2>
          <p className="text-sm mt-2">{t("tableFigureNotFoundOrRemoved")}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col bg-white overflow-hidden">
      {/* Header */}
      <div className="flex justify-between items-center p-4 border-b border-gray-200">
        <div className="flex items-center gap-2">
          <FileIcon className="text-main-primary" />
          <h2 className="text-lg font-semibold text-text-black">
            {t("tableFigureMasterDetails")}
          </h2>
        </div>
        <div className="flex items-center gap-2">
          <EditButton onClick={handleEditClick} />
          <DeleteButton onClick={handleDeleteClick} />
          <button
            className="p-2 hover:bg-gray-100 rounded-lg"
            onClick={onClose}
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                d="M6 18L18 6M6 6l12 12"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
              />
            </svg>
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto">
        <div className="p-4 space-y-6">
          {/* Table Figure Details */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-text-black">
              {tCommon("details")}
            </h3>
            <div className="space-y-4">
              <div className="flex items-center">
                <p className="w-48 text-body-m text-text-grey">
                  {tCommon("id")}
                </p>
                <p className="text-body-m-bold text-text-black font-mono break-all">
                  {tableFigureData.id}
                </p>
              </div>
              <div className="flex items-center">
                <p className="w-48 text-body-m text-text-grey">
                  {tCommon("tableName")}
                </p>
                <p className="text-body-m-bold text-text-black">
                  {tableFigureData.name || "—"}
                </p>
              </div>
              <div className="flex items-center">
                <p className="w-48 text-body-m text-text-grey">
                  {tCommon("extractedTableType")}
                </p>
                <p className="text-body-m-bold text-text-black">
                  {getTypeDisplay(tableFigureData.extractedType)}
                </p>
              </div>
            </div>
          </div>

          {/* Table Figure Preview */}
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-semibold text-text-black">
                {tCommon("preview")}
              </h3>
              {/* Zoom Controls */}
              <div className="flex items-center gap-2">
                <button
                  className="px-3 py-1.5 text-sm border border-gray-300 rounded hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  disabled={previewLoading || !imageSrc}
                  title="Fit to view"
                  onClick={() => setZoom(100)}
                >
                  Fit
                </button>
                <button
                  className="px-3 py-1.5 text-sm border border-gray-300 rounded hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  disabled={previewLoading || !imageSrc || zoom <= 25}
                  title="Zoom out"
                  onClick={() => setZoom((prev) => Math.max(25, prev - 25))}
                >
                  −
                </button>
                <span className="text-sm text-gray-600 min-w-[4rem] text-center">
                  {zoom}%
                </span>
                <button
                  className="px-3 py-1.5 text-sm border border-gray-300 rounded hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  disabled={previewLoading || !imageSrc || zoom >= 400}
                  title="Zoom in"
                  onClick={() => setZoom((prev) => Math.min(400, prev + 25))}
                >
                  +
                </button>
              </div>
            </div>
            <div className="h-64 border border-gray-200 rounded-lg overflow-auto bg-gray-50 relative">
              {previewLoading ? (
                <div className="absolute inset-0 flex items-center justify-center">
                  <LoadingIndicator size="lg" />
                </div>
              ) : imageSrc ? (
                <div className="inline-block min-w-full min-h-full flex items-center justify-center p-4">
                  <img
                    alt="Figure preview"
                    className="max-w-none transition-transform duration-200"
                    src={imageSrc}
                    style={{
                      transform: `scale(${zoom / 100})`,
                      transformOrigin: "center",
                    }}
                  />
                </div>
              ) : (
                <div className="absolute inset-0 flex items-center justify-center text-gray-500">
                  {t("noImageAvailable") || "No image available"}
                </div>
              )}
            </div>
          </div>

          {/* Table Figure Data */}
          {tableFigureData.columns && tableFigureData.records && (
            <div className="space-y-4">
              <button
                className="flex justify-between items-center w-full"
                onClick={() =>
                  setIsTableFigureTableExpanded(!isTableFigureTableExpanded)
                }
              >
                <h3 className="text-lg font-semibold">
                  {t("tableFigureData")}
                </h3>
                <svg
                  className={`w-6 h-6 transform transition-transform ${
                    isTableFigureTableExpanded ? "rotate-180" : ""
                  }`}
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    d="M19 9l-7 7-7-7"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                  />
                </svg>
              </button>
              {isTableFigureTableExpanded && renderTableFigureTable()}
            </div>
          )}
        </div>
      </div>

      {/* Modals */}
      <TableFigureEditModal
        figure={tableFigureData}
        isOpen={isEditModalOpen}
        onClose={handleEditModalClose}
        onSuccess={handleEditSuccess}
      />

      <TableFigureDeleteModal
        figure={tableFigureData}
        isOpen={isDeleteModalOpen}
        onClose={handleDeleteModalClose}
        onSuccess={handleDeleteSuccess}
      />
    </div>
  );
};

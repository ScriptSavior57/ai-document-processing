import React from "react";
import Link from "next/link";
import { SortDescriptor } from "@heroui/react";
import { useTranslation } from "react-i18next";

import LoadingIndicator from "@/components/common/loading-indicator";

type Item = {
  id: string;
  [key: string]: any;
};

type Column = {
  key: string;
  label: string;
  sortable?: boolean;
  width?: string;
  href?: string;
  renderCell?: (item: Item) => React.ReactNode;
};

type CustomTableProps = {
  columns: Column[];
  items: Item[];
  className?: string;
  sortDescriptor?: SortDescriptor;
  onSortChange?: (descriptor: SortDescriptor) => void;
  onRowClick?: (item: Item, event: React.MouseEvent) => void;
  loading?: boolean;
};

export const CustomTable = ({
  columns,
  items,
  className,
  sortDescriptor,
  onSortChange,
  onRowClick,
  loading,
}: CustomTableProps) => {
  const { t } = useTranslation("common");

  const handleSort = (columnKey: string) => {
    if (onSortChange) {
      // Pass the current sort descriptor but with the new column key
      onSortChange({
        column: columnKey,
        direction: sortDescriptor?.direction || "descending", // Default to descending
      });
    }
  };

  const handleRowClick = (item: Item, event: React.MouseEvent) => {
    if (onRowClick) {
      onRowClick(item, event);
    }
  };

  const renderSortIcon = (column: Column) => {
    if (!column.sortable) return null;

    const isSorted = sortDescriptor?.column === column.key;
    const isDescending = sortDescriptor?.direction === "descending";

    return (
      <svg
        className={`w-4 h-4 transition-transform ${
          isSorted ? "text-main-primary" : "text-text-disabled"
        } ${isSorted && isDescending ? "rotate-180" : ""}`}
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
    );
  };

  return (
    <div
      className={`relative border border-border rounded-lg overflow-x-auto ${className}`}
    >
      {loading && (
        <div className="absolute inset-0 flex items-center justify-center bg-white bg-opacity-75 z-10">
          <LoadingIndicator size="lg" />
        </div>
      )}
      <div className="min-w-full">
        <table className="w-full">
          <colgroup>
            {columns.map((col) => (
              <col key={col.key} style={{ width: col.width }} />
            ))}
          </colgroup>
          <thead>
            <tr className="border-b border-border">
              {columns.map((column) => (
                <th
                  key={column.key}
                  className="h-12 px-4 text-left text-sm font-semibold text-main-primary bg-gray-50"
                >
                  {column.sortable ? (
                    <button
                      className="flex items-center gap-2 h-full text-left hover:text-main-primary transition-colors"
                      type="button"
                      onClick={() => handleSort(column.key)}
                    >
                      <span>{column.label}</span>
                      {renderSortIcon(column)}
                    </button>
                  ) : (
                    <div className="flex items-center h-full">
                      <span>{column.label}</span>
                    </div>
                  )}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="bg-background-white">
            {items.length > 0 ? (
              items.map((item, index) => (
                <tr
                  key={item.id}
                  className={`border-b border-border hover:bg-gray-50 transition-colors ${
                    index % 2 === 0 ? "bg-white" : "bg-gray-25"
                  } ${onRowClick ? "cursor-pointer" : ""}`}
                  onClick={(event) => handleRowClick(item, event)}
                >
                  {columns.map((column) => (
                    <td
                      key={column.key}
                      className="px-4 py-3 align-middle text-sm text-text-black"
                    >
                      {column.href ? (
                        <Link
                          className="text-main-primary hover:underline"
                          href={column.href.replace("[id]", item.id)}
                        >
                          {column.renderCell
                            ? column.renderCell(item)
                            : item[column.key]}
                        </Link>
                      ) : column.renderCell ? (
                        column.renderCell(item)
                      ) : (
                        <div
                          className={column.key == "id" ? "line-clamp-1" : ""}
                        >
                          {item[column.key]}
                        </div>
                      )}
                    </td>
                  ))}
                </tr>
              ))
            ) : (
              <tr>
                <td
                  className="px-4 py-8 text-center text-text-grey"
                  colSpan={columns.length}
                >
                  {t("noData")}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

"use client";

import type { TableFigureResponseType } from "@/types/table-figure-types";

import { Input } from "@heroui/input";
import { Select, SelectItem } from "@heroui/select";
import {
  Table,
  TableHeader,
  TableBody,
  TableColumn,
  TableRow,
  TableCell,
} from "@heroui/table";
import { useRouter } from "next/navigation";
import { useEffect, useState, useContext } from "react";
import { Pagination } from "@heroui/pagination";
import { useTranslation } from "react-i18next";

import { getExtractedTableTypeLabel } from "@/types/table-figure-types";
// Note: This component uses FigureContext which is now scoped to table-figure routes
// If this component is used, it must be within a route that has TableFigureLayout
import FigureContext from "@/app/(authorized)/jobs/[jobId]/generations/[generationId]/table-figure/table-figure-context";
import { SearchIcon } from "@/components/icons";
import LoadingIndicator from "@/components/common/loading-indicator";

interface TableFigureListTableProps {
  jobId: string;
  generationId?: string;
}

export default function TableFigureListTable({
  jobId,
  generationId,
}: TableFigureListTableProps) {
  const router = useRouter();
  const { t } = useTranslation("figures");

  const {
    figures,
    loadingFigures,
    page,
    setPage,
    totalPages,
    fetchFigures,
    currentJobId,
  } = useContext(FigureContext);

  const [typeFilter, setTypeFilter] = useState<string>("");
  const [areaFilter, setAreaFilter] = useState<string>("");
  const [searchTerm, setSearchTerm] = useState<string>("");
  const [filteredFigures, setFilteredFigures] = useState<
    TableFigureResponseType[]
  >([]);

  // Helper function to check if extracted type is dummy content
  const getExtractedTypeDisplay = (
    extractedType: string | null | undefined,
  ) => {
    const returnVal = getExtractedTableTypeLabel(extractedType, t);

    if (
      returnVal === "—" ||
      returnVal.toLowerCase().includes("dummy") ||
      returnVal.includes("Unknown") ||
      returnVal.includes("Unknown")
    ) {
      return { text: returnVal, isDummy: true };
    }

    return { text: returnVal, isDummy: false };
  };

  const types = [
    { id: "", name: t("allTypes") || "All Types" },
    { id: "Layout", name: t("types.layout") || "Layout" },
    { id: "Elevation", name: t("types.elevation") || "Elevation" },
    { id: "Section", name: t("types.section") || "Section" },
    { id: "Detail", name: t("types.detail") || "Detail" },
    { id: "Plan", name: t("types.plan") || "Plan" },
  ];

  const areas = [
    { id: "", name: t("allAreas") || "All Areas" },
    { id: "1", name: "< 150 m²" },
    { id: "2", name: "150-200 m²" },
    { id: "3", name: "200-250 m²" },
    { id: "4", name: "> 250 m²" },
  ];

  useEffect(() => {
    if (jobId && jobId !== currentJobId) {
      fetchFigures(jobId);
    }
  }, [jobId, currentJobId, fetchFigures]);

  useEffect(() => {
    let filtered = [...figures];

    if (typeFilter) {
      filtered = filtered.filter(
        (figure) => figure.extractedType === typeFilter,
      );
    }

    if (areaFilter) {
      filtered = filtered.filter(() => {
        return true;
        // if (!figure.area) return false;

        // const area = parseFloat(figure.area.toString());

        // switch (areaFilter) {
        //   case "1":
        //     return area < 150;
        //   case "2":
        //     return area >= 150 && area < 200;
        //   case "3":
        //     return area >= 200 && area < 250;
        //   case "4":
        //     return area >= 250;
        //   default:
        //     return true;
        // }
      });
    }

    if (searchTerm) {
      filtered = filtered.filter((figure) =>
        figure.name?.toLowerCase().includes(searchTerm.toLowerCase()),
      );
    }

    setFilteredFigures(filtered);
  }, [figures, typeFilter, areaFilter, searchTerm]);

  const handleRowClick = (tableFigureId: string) => {
    router.push(
      `/jobs/${jobId}/generations/${generationId}/table-figure/${tableFigureId}`,
    );
  };

  const handleTypeFilterChange = (value: string) => {
    setTypeFilter(value);
  };

  const handleAreaFilterChange = (value: string) => {
    setAreaFilter(value);
  };

  const handleSearchChange = (value: string) => {
    setSearchTerm(value);
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
    fetchFigures(jobId);
  };

  return (
    <div className="space-y-6">
      {/* Filters Toolbar */}
      <div className="bg-content1 rounded-lg shadow p-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Select
            className="max-w-xs"
            label="Filter by Type"
            placeholder="Select Type"
            selectedKeys={typeFilter ? [typeFilter] : []}
            onSelectionChange={(keys) =>
              handleTypeFilterChange(Array.from(keys)[0] as string)
            }
          >
            {types.map((type) => (
              <SelectItem key={type.id}>{type.name}</SelectItem>
            ))}
          </Select>

          <Select
            className="max-w-xs"
            label="Filter by Area"
            placeholder="Select Area"
            selectedKeys={areaFilter ? [areaFilter] : []}
            onSelectionChange={(keys) =>
              handleAreaFilterChange(Array.from(keys)[0] as string)
            }
          >
            {areas.map((area) => (
              <SelectItem key={area.id}>{area.name}</SelectItem>
            ))}
          </Select>

          <div className="md:col-span-1">
            <Input
              className="w-full"
              placeholder="Search figures..."
              startContent={<SearchIcon className="text-default-400" />}
              value={searchTerm}
              variant="bordered"
              onValueChange={handleSearchChange}
            />
          </div>
        </div>
      </div>

      {/* Figure List */}
      <div className="bg-content1 rounded-lg shadow">
        {loadingFigures ? (
          <div className="flex justify-center items-center p-10">
            <LoadingIndicator size="lg" />
          </div>
        ) : (
          <>
            <Table aria-label="Figure list table">
              <TableHeader>
                <TableColumn>NUMBER</TableColumn>
                <TableColumn>NAME</TableColumn>
                <TableColumn>TYPE</TableColumn>
                <TableColumn>AREA</TableColumn>
              </TableHeader>
              <TableBody>
                {filteredFigures.length > 0 ? (
                  filteredFigures.map((figure) => (
                    <TableRow
                      key={figure.id}
                      className="cursor-pointer hover:bg-gray-100"
                      onClick={() => handleRowClick(figure.id)}
                    >
                      <TableCell>{"-"}</TableCell>
                      <TableCell>
                        <span
                          className={
                            figure.name?.toLowerCase().includes("dummy")
                              ? "text-gray-500 italic"
                              : ""
                          }
                        >
                          {figure.name}
                        </span>
                      </TableCell>
                      <TableCell>
                        {(() => {
                          const { text, isDummy } = getExtractedTypeDisplay(
                            figure.extractedType,
                          );

                          return (
                            <span
                              className={isDummy ? "text-gray-500 italic" : ""}
                            >
                              {text}
                            </span>
                          );
                        })()}
                      </TableCell>
                      <TableCell>{"-"}</TableCell>
                    </TableRow>
                  ))
                ) : (
                  <TableRow>
                    <TableCell colSpan={4}>
                      <div className="text-center p-4">No figures found</div>
                    </TableCell>
                  </TableRow>
                )}
              </TableBody>
            </Table>

            {totalPages > 1 && (
              <div className="flex justify-center py-4">
                <Pagination
                  initialPage={page}
                  total={totalPages}
                  onChange={handlePageChange}
                />
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

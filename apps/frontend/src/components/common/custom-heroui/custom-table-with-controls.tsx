import React, { useState, useMemo, useEffect } from "react";
import { SortDescriptor } from "@heroui/react";

import { CustomSearchBar } from "./custom-search-bar";
import { CustomSearchWithType } from "./custom-search-with-type";
import { CustomCountPerPage } from "./custom-count-per-page";
import { CustomTable } from "./custom-table";
import { CustomPagination } from "./custom-pagination";

type Item = {
  id: string;
  [key: string]: any;
};

type Column = {
  key: string;
  label: string;
  sortable?: boolean;
  renderCell?: (item: Item) => React.ReactNode;
};

type SearchType = "jobNumber" | "name";

type TableWithControlsProps = {
  columns: Column[];
  items: Item[];
  loading?: boolean;
  onRowClick?: (item: Item, event: React.MouseEvent) => void;
  onSearchChange?: (value: string) => void;
  onSearchTypeChange?: (type: SearchType) => void;
  onItemsPerPageChange?: (value: string) => void;
  onPageChange?: (page: number) => void;
  onSortChange?: (descriptor: SortDescriptor) => void;
  sortDescriptor?: SortDescriptor;
  page?: number;
  countPerPage?: number;
  totalCount?: number;
  searchType?: SearchType;
  enableSearchType?: boolean;
};

export const TableWithControls = ({
  columns,
  items,
  loading,
  onRowClick,
  onSearchChange,
  onSearchTypeChange,
  onItemsPerPageChange,
  onPageChange,
  onSortChange,
  sortDescriptor: controlledSortDescriptor,
  page: controlledPage,
  countPerPage: controlledCountPerPage,
  totalCount,
  searchType = "jobNumber",
  enableSearchType = false,
}: TableWithControlsProps) => {
  const [searchValue, setSearchValue] = useState("");
  const [uncontrolledItemsPerPage, setUncontrolledItemsPerPage] =
    useState("10");
  const [uncontrolledCurrentPage, setUncontrolledCurrentPage] = useState(1);
  const [uncontrolledSortDescriptor, setUncontrolledSortDescriptor] =
    useState<SortDescriptor>({
      column: "",
      direction: "descending",
    });

  const itemsPerPage =
    controlledCountPerPage?.toString() ?? uncontrolledItemsPerPage;
  const currentPage = controlledPage ?? uncontrolledCurrentPage;
  const sortDescriptor = controlledSortDescriptor ?? uncontrolledSortDescriptor;

  useEffect(() => {
    if (controlledPage === undefined) {
      setUncontrolledCurrentPage(1);
    }
  }, [items, controlledPage]);

  const filteredItems = useMemo(() => {
    // If totalCount is defined, we assume server-side filtering
    if (totalCount !== undefined) {
      return items;
    }
    let filtered = [...items];

    if (searchValue) {
      filtered = filtered.filter((item) =>
        Object.values(item).some((value) =>
          String(value).toLowerCase().includes(searchValue.toLowerCase()),
        ),
      );
    }

    return filtered;
  }, [items, searchValue, totalCount]);

  const sortedItems = useMemo(() => {
    // If totalCount is defined, we assume server-side sorting and pagination
    if (totalCount !== undefined) {
      return filteredItems; // Data is already sorted by the server
    }

    if (!sortDescriptor) {
      return filteredItems;
    }

    return [...filteredItems].sort((a, b) => {
      const first = a[sortDescriptor.column as string];
      const second = b[sortDescriptor.column as string];
      const cmp = first < second ? -1 : first > second ? 1 : 0;

      return sortDescriptor.direction === "descending" ? -cmp : cmp;
    });
  }, [sortDescriptor, filteredItems, totalCount]);

  const paginatedItems = useMemo(() => {
    if (totalCount !== undefined) {
      return sortedItems;
    }

    const start = (currentPage - 1) * parseInt(itemsPerPage);
    const end = start + parseInt(itemsPerPage);

    return sortedItems.slice(start, end);
  }, [currentPage, itemsPerPage, sortedItems, totalCount]);

  const handleSortChange = (descriptor: SortDescriptor) => {
    if (onSortChange) {
      onSortChange(descriptor);
    } else {
      setUncontrolledSortDescriptor(descriptor);
    }
    if (controlledPage === undefined) {
      setUncontrolledCurrentPage(1);
    }
  };

  const handleSearchChange = (value: string) => {
    setSearchValue(value);
    if (controlledPage === undefined) {
      setUncontrolledCurrentPage(1);
    }
    if (onSearchChange) {
      onSearchChange(value);
    }
  };

  const handlePageChange = (page: number) => {
    if (onPageChange) {
      onPageChange(page);
    }
    if (controlledPage === undefined) {
      setUncontrolledCurrentPage(page);
    }
  };

  const handleItemsPerPageChange = (value: string) => {
    if (onItemsPerPageChange) {
      onItemsPerPageChange(value);
    }
    if (controlledCountPerPage === undefined) {
      setUncontrolledItemsPerPage(value);
      setUncontrolledCurrentPage(1);
    }
  };

  const totalItems = totalCount ?? filteredItems.length;

  const handleSearchTypeChange = (type: SearchType) => {
    if (onSearchTypeChange) {
      onSearchTypeChange(type);
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-start gap-4">
        <div className="flex-1">
          {enableSearchType ? (
            <CustomSearchWithType
              searchType={searchType}
              value={searchValue}
              onChange={handleSearchChange}
              onSearchTypeChange={handleSearchTypeChange}
            />
          ) : (
            <CustomSearchBar
              value={searchValue}
              onChange={handleSearchChange}
            />
          )}
        </div>
        <div className="flex-shrink-0">
          <CustomCountPerPage
            value={itemsPerPage}
            onChange={handleItemsPerPageChange}
          />
        </div>
      </div>
      <CustomTable
        columns={columns}
        items={paginatedItems}
        loading={loading}
        sortDescriptor={sortDescriptor}
        onRowClick={onRowClick}
        onSortChange={handleSortChange}
      />
      {paginatedItems.length > 0 && (
        <CustomPagination
          key={`pagination-${totalItems}-${itemsPerPage}`}
          page={currentPage}
          rowsPerPage={parseInt(itemsPerPage, 10)}
          totalItems={totalItems}
          onChange={handlePageChange}
        />
      )}
    </div>
  );
};

import React from "react";
import { Pagination as HeroPagination, PaginationProps } from "@heroui/react";
import { useTranslation } from "react-i18next";

type CustomPaginationProps = Omit<
  PaginationProps,
  "classNames" | "variant" | "total"
> & {
  className?: string;
  totalItems: number;
  rowsPerPage: number;
};

export const CustomPagination = ({
  totalItems,
  rowsPerPage,
  page = 1,
  className,
  ...props
}: CustomPaginationProps) => {
  const { t, i18n } = useTranslation("common");
  const totalPages = Math.ceil(totalItems / rowsPerPage);
  const startItem = totalItems === 0 ? 0 : (page - 1) * rowsPerPage + 1;
  const endItem = Math.min(page * rowsPerPage, totalItems);

  const classNames = {
    base: "gap-1",
    item: "w-10 h-10 text-sm rounded-lg bg-background-white text-main-primary data-[hover=true]:bg-main-primary/10",
    cursor:
      "w-10 h-10 text-sm rounded-lg bg-main-primary text-background-white font-bold",
    prev: "w-10 h-10 text-sm rounded-lg bg-background-white text-main-primary data-[hover=true]:bg-main-primary/10",
    next: "w-10 h-10 text-sm rounded-lg bg-background-white text-main-primary data-[hover=true]:bg-main-primary/10",
    dots: "w-10 h-10 text-sm rounded-lg bg-background-white text-main-primary",
  };

  const renderPaginationInfo = () => {
    const currentLanguage = i18n.language;

    if (currentLanguage === "ja") {
      // Japanese format: "1-10 items shown / 100 total"
      return (
        <>
          {startItem}-{endItem}
          {t("showingItems")} / {totalItems}
          {t("outOfTotal")}
        </>
      );
    } else {
      // English format: "Showing 1-10 of 100 items"
      return (
        <>
          Showing {startItem}-{endItem} of {totalItems}{" "}
          {totalItems === 1 ? "item" : "items"}
        </>
      );
    }
  };

  return (
    <div
      className={`flex justify-between items-center p-4 bg-background-white-secondary rounded-lg ${className}`}
    >
      <span className="text-body-m text-text-black">
        {renderPaginationInfo()}
      </span>
      <HeroPagination
        {...props}
        showControls
        classNames={classNames}
        page={page}
        total={totalPages}
        variant="flat"
      />
    </div>
  );
};

import { Button, Link, Pagination } from "@heroui/react";
import {
  Table,
  TableBody,
  TableCell,
  TableColumn,
  TableHeader,
  TableRow,
} from "@heroui/table";
import { useTranslation } from "react-i18next";
import { SquarePen, Trash2 } from "lucide-react";

import LoadingIndicator from "./loading-indicator";

type Action = {
  type?: "edit" | "delete" | any;
  onClick?: (row?: { [key: string]: any }) => void;
};

type Column = {
  actions?: Action[] | null;
  align?: "start" | "center" | "end" | any;
  href?: string | null;
  key: string;
  label: string;
  render?: (row: any) => React.ReactNode | null;
};

type PaginationTableProps = {
  cols: Array<Column>;
  data: any;
  loading?: boolean;
  page?: number;
  onPageChange?: (page: number) => void;
};

export const defaultPaginationTableData = {
  items: [],
  meta: { totalCount: 0 },
};

export default function PaginationTable(props: PaginationTableProps) {
  const { t } = useTranslation();

  return (
    <div>
      <Table
        aria-label="Paginated dynamic table"
        bottomContent={
          props.data.meta.totalPages > 1 && (
            <div className="flex w-full justify-center py-2">
              <Pagination
                isCompact
                showControls
                page={props.page}
                total={props.data.meta.totalPages}
                onChange={(p) => props.onPageChange?.(p)}
              />
            </div>
          )
        }
        classNames={{
          th: "text-[#32ADE6] font-semibold",
        }}
      >
        <TableHeader>
          {props.cols.map((col) => (
            <TableColumn key={col.key} align={col.align}>
              {col.label}
            </TableColumn>
          ))}
        </TableHeader>
        <TableBody
          isLoading={props.loading}
          loadingContent={
            <div className="w-[100%] h-[100%] flex items-center justify-center bg-white bg-opacity-60">
              <LoadingIndicator size="lg" />
            </div>
          }
        >
          {props.data.items.length > 0 ? (
            props.data.items.map(
              (row: { [key: string]: any }, index: number) => (
                <TableRow key={index}>
                  {props.cols.map((col) => (
                    <TableCell key={col.key}>
                      {col.render ? (
                        col.render(row)
                      ) : col.actions ? (
                        <div className="flex justify-center gap-2">
                          {col.actions.map((action) => {
                            if (action.type === "edit") {
                              return (
                                <Button
                                  key="edit"
                                  isIconOnly
                                  color="primary"
                                  size="sm"
                                  variant="light"
                                  onPress={() =>
                                    action.onClick && action.onClick(row)
                                  }
                                >
                                  <SquarePen />
                                </Button>
                              );
                            } else if (action.type === "delete") {
                              return (
                                <Button
                                  key="delete"
                                  isIconOnly
                                  color="danger"
                                  size="sm"
                                  variant="light"
                                  onPress={() =>
                                    action.onClick && action.onClick(row)
                                  }
                                >
                                  <Trash2 />
                                </Button>
                              );
                            }
                          })}
                        </div>
                      ) : col.href ? (
                        <Link href={col.href.replace("[id]", row.id)}>
                          {row[col.key]}
                        </Link>
                      ) : (
                        (row[col.key] ?? "")
                      )}
                    </TableCell>
                  ))}
                </TableRow>
              ),
            )
          ) : (
            <TableRow>
              <TableCell colSpan={props.cols.length}>
                <div className="text-center text-gray-500 py-4">
                  {props.loading ? t("loading") : t("noData")}
                </div>
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>
    </div>
  );
}

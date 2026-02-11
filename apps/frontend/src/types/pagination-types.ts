import { components } from "./swagger/schema";

export type PaginationMetaType =
  components["schemas"]["ApplicationPaginationMetaDto"];

export const defaultPaginationMeta: PaginationMetaType = {
  page: 0,
  countPerPage: 10,
  totalPages: 0,
  totalCount: 0,
};

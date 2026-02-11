import { components } from "@/types/swagger/schema";

export type FileResponseType =
  components["schemas"]["ApplicationFileResponseDto"];

export type FilePaginatedResponseType =
  components["schemas"]["ApplicationFilePaginationResponseDto"];

export type FileUpdateMetadataType = {
  fileName?: string;
  contentType?: string;
  type?: string;
};

export type FileUpdateRequestType = {
  file?: File;
  metadata?: FileUpdateMetadataType;
};

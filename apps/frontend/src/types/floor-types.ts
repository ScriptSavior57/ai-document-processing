import type { paths, components } from "@/types/swagger/schema";

export type FloorPaginatedRequestType =
  paths["/api/v1/floors"]["get"]["parameters"]["query"];

export type FloorPaginatedResponseType =
  components["schemas"]["ApplicationFloorPaginatedResponseDto"];

export type FloorResponseType =
  components["schemas"]["ApplicationFloorResponseDto"];

export type FloorExpandedResponseType =
  components["schemas"]["ApplicationFloorExpandedResponseDto"];

export type FloorCreateRequestType =
  components["schemas"]["ApplicationFloorCreateRequestDto"];

export type FloorUpdateRequestType =
  components["schemas"]["ApplicationFloorUpdateRequestDto"];

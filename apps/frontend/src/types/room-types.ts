import { paths, components } from "./swagger/schema";

export type RoomPaginatedRequestType =
  paths["/api/v1/rooms"]["get"]["parameters"]["query"];

export type RoomPaginatedResponseType =
  components["schemas"]["ApplicationRoomPaginatedResponseDto"];

export type RoomResponseType =
  components["schemas"]["ApplicationRoomResponseDto"];

export type RoomExpandResponseType =
  components["schemas"]["ApplicationRoomExpandResponseDto"];

export type RoomCreateRequestType =
  components["schemas"]["ApplicationRoomCreateRequestDto"];

export type RoomUpdateRequestType =
  components["schemas"]["ApplicationRoomUpdateRequestDto"];

import { components } from "@/types/swagger/schema";

// Login request type
export type LoginRequest =
  components["schemas"]["ApplicationAuthLoginRequestDto"];

// User response type
export type UserResponse =
  components["schemas"]["ApplicationAuthLoginResponseDto"];

export type User = components["schemas"]["ApplicationUserResponseDto"];

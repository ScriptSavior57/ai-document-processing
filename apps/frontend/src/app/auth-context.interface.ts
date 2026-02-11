import type { LoginRequest, User } from "@/types/auth-types";

export interface AuthContextType {
  user: User | null;
  loading: boolean;
  // error: string | null;
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => void;
  isAdmin: () => boolean;
  isManager: () => boolean;
  isEditor: () => boolean;
  hasRole: (allowedRoles: string[]) => boolean;
}

"use client";

import type { LoginRequest, User } from "@/types/auth-types";
import type { AuthContextType } from "./auth-context.interface";

import React, {
  createContext,
  useContext,
  useState,
  useEffect,
  useRef,
} from "react";
import { useRouter, usePathname } from "next/navigation";
import { deleteCookie, setCookie } from "cookies-next";
import { addToast } from "@heroui/react";
import { useTranslation } from "react-i18next";

import { COOKIE_NAME } from "@/lib/config/vars";
import { authService } from "@/lib/services/auth-service";

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// List of paths that don't require auth check
const NO_AUTH_CHECK_PATHS = ["/login", "/forgot-password"];

// Role-based home pages
const ROLE_HOME_PAGES = {
  ADMINISTRATOR: "/",
  MANAGER: "/",
  EDITOR: "/",
} as const;

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [isInitialLoad, setIsInitialLoad] = useState(true);
  const router = useRouter();
  const pathname = usePathname();
  const { t } = useTranslation("login");
  const { t: tCommon } = useTranslation("common");
  const hasCheckedAuth = useRef(false);
  const isMounted = useRef(false);

  // Only check auth once on initial mount
  useEffect(() => {
    if (isMounted.current) return; // Already mounted, skip
    isMounted.current = true;

    // Skip auth check for no-auth paths
    if (NO_AUTH_CHECK_PATHS.includes(pathname)) {
      setLoading(false);
      setIsInitialLoad(false);

      return;
    }

    // Check auth on initial mount only
    hasCheckedAuth.current = true;
    checkAuth();
  }, []); // Only run on mount

  // Handle pathname changes for no-auth paths
  useEffect(() => {
    if (NO_AUTH_CHECK_PATHS.includes(pathname)) {
      setLoading(false);
      setIsInitialLoad(false);
    }
  }, [pathname]);

  // Re-check auth if user becomes null (session expired scenario)
  useEffect(() => {
    if (
      !user &&
      hasCheckedAuth.current &&
      !NO_AUTH_CHECK_PATHS.includes(pathname) &&
      isMounted.current
    ) {
      // User was logged out or session expired, reset and re-check
      hasCheckedAuth.current = false;
      checkAuth();
    }
  }, [user, pathname]);

  const getHomePageByRole = (userRole: string) => {
    return ROLE_HOME_PAGES[userRole as keyof typeof ROLE_HOME_PAGES] || "/";
  };

  const login = async (credential: LoginRequest) => {
    setLoading(true);
    authService
      .login(credential)
      .then((userData) => {
        if (userData && userData.user) {
          setUser(userData.user);
          setCookie(COOKIE_NAME, JSON.stringify(userData), {
            maxAge: 60 * 60 * 24, // 1 day (adjust as needed)
            // path: '/',
            // secure: process.env.NODE_ENV === 'production',
            // sameSite: 'lax',
          });
          // Redirect based on user role
          const homePage = getHomePageByRole(userData.user.role);

          router.push(homePage);
        } else {
          addToast({
            title: t("login"),
            timeout: 5000,
            description: t("invalidCredentials"),
            color: "danger",
          });
        }
      })
      .catch((err) => {
        console.error("login", err);

        let errorTitle = t("loginFailed");
        let errorDescription = t("invalidCredentials");

        // Handle different error scenarios
        if (err.response) {
          // Server responded with error status
          if (err.response.status === 404) {
            errorDescription = t("userNotFound");
          } else if (err.response.status === 401) {
            errorDescription = t("invalidCredentials");
          } else if (err.response.status >= 500) {
            errorDescription = tCommon("serverError");
          }
        } else if (err.request) {
          // Request was made but no response received (network issues, server down, etc.)
          errorDescription = tCommon("networkError");
        } else if (
          err.code === "NETWORK_ERROR" ||
          err.message?.includes("Network Error")
        ) {
          // Explicit network error
          errorDescription = tCommon("networkError");
        } else if (!navigator.onLine) {
          // Browser is offline
          errorDescription = tCommon("networkError");
        } else {
          // Something else happened
          errorDescription = tCommon("serverError");
        }

        addToast({
          title: errorTitle,
          timeout: 5000,
          description: errorDescription,
          color: "danger",
        });
      })
      .finally(() => {
        setLoading(false);
      });
  };

  const handleAuthError = () => {
    setUser(null);
    deleteCookie(COOKIE_NAME);
    hasCheckedAuth.current = false;
    if (!NO_AUTH_CHECK_PATHS.includes(pathname)) {
      router.push("/login");
      addToast({
        title: t("sessionExpired"),
        timeout: 5000,
        description: t("pleaseLoginAgain"),
        color: "warning",
      });
    }
  };

  const checkAuth = async () => {
    // Prevent concurrent auth checks
    if (loading && hasCheckedAuth.current) {
      return;
    }

    setLoading(true);
    authService
      .me()
      .then((userData) => {
        if (userData) {
          setUser(userData);
          hasCheckedAuth.current = true;
        } else {
          console.error("checkAuth");
          handleAuthError();
          hasCheckedAuth.current = false;
        }
      })
      .catch((err) => {
        console.error("me", err);
        hasCheckedAuth.current = false;
        if (err.response?.status === 401) {
          handleAuthError();
        } else if (!NO_AUTH_CHECK_PATHS.includes(pathname)) {
          router.push("/login");
        }
      })
      .finally(() => {
        setLoading(false);
        setIsInitialLoad(false);
      });
  };

  const logout = async () => {
    setLoading(true);
    authService
      .logout()
      .then((_res) => {
        setUser(null);
        deleteCookie(COOKIE_NAME);
        router.push("/login");
      })
      .catch((_err) => {
        console.error("logout error:", _err);
        // Even if logout API fails, clear local state
        setUser(null);
        deleteCookie(COOKIE_NAME);
        router.push("/login");
      })
      .finally(() => {
        setLoading(false);
      });
  };

  const isAdmin = () => user?.role === "ADMINISTRATOR";
  const isManager = () => user?.role === "MANAGER";
  const isEditor = () => user?.role === "EDITOR";
  const hasRole = (allowedRoles: string[]) =>
    allowedRoles.includes(user?.role ?? "");

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        logout,
        isAdmin,
        isManager,
        isEditor,
        hasRole,
      }}
    >
      {isInitialLoad ? null : children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (context === undefined) {
    throw new Error("useAuth() must be used within an AuthProvider");
  }

  return context;
}

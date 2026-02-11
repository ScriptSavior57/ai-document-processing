import axios, {
  AxiosError,
  InternalAxiosRequestConfig,
  AxiosResponse,
} from "axios";
import { getCookie, deleteCookie } from "cookies-next";

import { BACKEND_URL, COOKIE_NAME } from "@/lib/config/vars";

const api = axios.create({
  baseURL: BACKEND_URL,
  // withCredentials: true,
});

// List of paths that should not trigger auth redirect
const NO_AUTH_PATHS = ["/login", "/api/v1/login"];

api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const meCookie = getCookie(COOKIE_NAME);

    if (meCookie) {
      try {
        const parsed = JSON.parse(meCookie as string);

        config.headers["Authorization"] = `Bearer ${parsed.accessToken}`;
      } catch {
        // Invalid cookie JSON - silently ignore
      }
    }

    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  },
);

api.interceptors.response.use(
  (response: AxiosResponse) => {
    return response;
  },
  (error: AxiosError) => {
    if (error.response) {
      // Handle authentication errors
      if (error.response.status === 401) {
        const requestPath = error.config?.url?.replace(BACKEND_URL, "") || "";

        if (requestPath.includes("/me")) {
          return Promise.reject(error);
        }

        deleteCookie(COOKIE_NAME);
        if (typeof window !== "undefined") {
          const currentPath = window.location.pathname;

          if (
            !NO_AUTH_PATHS.some(
              (path) =>
                currentPath.includes(path) || requestPath.includes(path),
            )
          ) {
            window.location.href = "/login";
          }
        }
      }
      // 403 and other errors are handled silently
    }
    // Network and other errors are handled silently

    return Promise.reject(error);
  },
);

export default api;

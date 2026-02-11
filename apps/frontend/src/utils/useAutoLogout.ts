"use client";

import { useEffect } from "react";
import { getCookie } from "cookies-next";

import { COOKIE_NAME } from "@/lib/config/vars";
import { useAuth } from "@/app/auth-context";

export const useAutoLogout = () => {
  const { logout } = useAuth();

  useEffect(() => {
    const token = getCookie(COOKIE_NAME);

    if (!token) return;
    try {
      //@ts-ignore
      const exp = JSON.parse(atob(token.split(".")[1])).exp;

      if (!exp) {
        console.warn("Token has no expiration");
        logout();

        return;
      }

      const now = Math.floor(Date.now() / 1000);
      const timeUntilExpiry = exp - now;

      if (timeUntilExpiry <= 0) {
        logout();
      } else {
        const timeout = setTimeout(() => {
          logout();
        }, timeUntilExpiry * 1000);

        return () => clearTimeout(timeout);
      }
    } catch (err) {
      console.error("Invalid token", err);
      logout();
    }
  }, []);
};

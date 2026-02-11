"use client";

import { useEffect, useState } from "react";

import i18n from "@/lib/i18n";

interface I18nProviderProps {
  children: React.ReactNode;
}

export function I18nProvider({ children }: I18nProviderProps) {
  const [isInitialized, setIsInitialized] = useState(false);

  useEffect(() => {
    if (i18n.isInitialized) {
      setIsInitialized(true);
    } else {
      i18n.on("initialized", () => {
        setIsInitialized(true);
      });
    }

    return () => {
      i18n.off("initialized");
    };
  }, []);

  if (!isInitialized) {
    return <div style={{ visibility: "hidden" }}>Loading...</div>;
  }

  return <>{children}</>;
}

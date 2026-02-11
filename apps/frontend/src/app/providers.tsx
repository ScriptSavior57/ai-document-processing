"use client";

import type { ThemeProviderProps } from "next-themes";

import * as React from "react";
import { HeroUIProvider } from "@heroui/system";
import { ToastProvider } from "@heroui/react";
import { useRouter } from "next/navigation";
import { ThemeProvider as NextThemesProvider } from "next-themes";

import { AuthProvider } from "./auth-context";
import { I18nProvider } from "./i18n-provider";

export interface ProvidersProps {
  children: React.ReactNode;
  themeProps?: ThemeProviderProps;
}

declare module "@react-types/shared" {
  interface RouterConfig {
    routerOptions: NonNullable<
      Parameters<ReturnType<typeof useRouter>["push"]>[1]
    >;
  }
}

export function Providers({ children, themeProps }: ProvidersProps) {
  const router = useRouter();

  return (
    <HeroUIProvider locale="en-US" navigate={router.push}>
      <NextThemesProvider {...themeProps}>
        <I18nProvider>
          <AuthProvider>
            {children}
            <ToastProvider placement="top-right" toastOffset={10} />
          </AuthProvider>
        </I18nProvider>
      </NextThemesProvider>
    </HeroUIProvider>
  );
}

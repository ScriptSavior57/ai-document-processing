"use client";

import React, { Component, ErrorInfo, ReactNode } from "react";
import { useTranslation } from "react-i18next";

import { WarningFillIcon, HomeIcon, RefreshIcon } from "@/components/icons";

interface ErrorBoundaryProps {
  children: ReactNode;
  fallback?: ReactNode;
  translations?: {
    title: string;
    description: string;
    refreshPage: string;
    goToHome: string;
    errorDetails: string;
  };
}

interface ErrorBoundaryState {
  hasError: boolean;
  error?: Error;
}

class ErrorBoundaryCore extends Component<
  ErrorBoundaryProps,
  ErrorBoundaryState
> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    // Update state so the next render will show the fallback UI
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    // You can log the error to an error reporting service here
    console.error("Error Boundary caught an error:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      // Return custom fallback UI or the provided fallback
      if (this.props.fallback) {
        return this.props.fallback;
      }

      // Use translations or fallback to English
      const t = this.props.translations || {
        title: "Something went wrong",
        description:
          "We're sorry, but something unexpected happened. Please try refreshing the page.",
        refreshPage: "Refresh Page",
        goToHome: "Go to Home",
        errorDetails: "Error Details (Dev Mode)",
      };

      return (
        <div className="min-h-screen flex items-center justify-center bg-background-white p-6">
          <div className="max-w-md w-full text-center">
            <div className="mb-6">
              <div className="flex justify-center mb-4">
                <WarningFillIcon className="text-red-500" size={64} />
              </div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                {t.title}
              </h2>
              <p className="text-gray-600 mb-6">{t.description}</p>
              <div className="space-y-3">
                <button
                  className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center justify-center gap-2"
                  onClick={() => window.location.reload()}
                >
                  <RefreshIcon className="text-white" size={16} />
                  {t.refreshPage}
                </button>
                <button
                  className="w-full px-4 py-2 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300 transition-colors flex items-center justify-center gap-2"
                  onClick={() => (window.location.href = "/")}
                >
                  <HomeIcon className="text-gray-800" size={16} />
                  {t.goToHome}
                </button>
              </div>
            </div>

            {process.env.NODE_ENV === "development" && this.state.error && (
              <details className="text-left bg-gray-100 p-4 rounded-lg text-sm">
                <summary className="font-semibold cursor-pointer">
                  {t.errorDetails}
                </summary>
                <pre className="mt-2 text-xs text-red-600 whitespace-pre-wrap">
                  {this.state.error.toString()}
                </pre>
              </details>
            )}
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

// Wrapper component that uses useTranslation hook
interface Props {
  children: ReactNode;
  fallback?: ReactNode;
}

export function ErrorBoundary({ children, fallback }: Props) {
  const { t } = useTranslation("common");

  const translations = {
    title: t("errorBoundary.title"),
    description: t("errorBoundary.description"),
    refreshPage: t("errorBoundary.refreshPage"),
    goToHome: t("errorBoundary.goToHome"),
    errorDetails: t("errorBoundary.errorDetails"),
  };

  return (
    <ErrorBoundaryCore fallback={fallback} translations={translations}>
      {children}
    </ErrorBoundaryCore>
  );
}

// Export the core class component for cases where translations aren't available
export { ErrorBoundaryCore };

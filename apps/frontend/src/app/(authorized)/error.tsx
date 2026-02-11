"use client";

import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import { useRouter } from "next/navigation";

import { WarningFillIcon, HomeIcon, RefreshIcon } from "@/components/icons";
import { PrimaryButton } from "@/components/common/button";

/**
 * Error boundary for authorized routes
 * Catches errors from pages in the (authorized) route group
 * Must be a Client Component
 */
export default function AuthorizedError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  const { t } = useTranslation("common");
  const router = useRouter();

  useEffect(() => {
    // Log the error to an error reporting service
    console.error("Authorized route error boundary caught an error:", error);
  }, [error]);

  return (
    <div className="flex items-center justify-center min-h-[400px] p-6">
      <div className="max-w-md w-full text-center">
        <div className="mb-6">
          <div className="flex justify-center mb-4">
            <WarningFillIcon className="text-danger" size={48} />
          </div>
          <h2 className="text-xl font-bold text-foreground mb-2">
            {t("errorBoundary.title", {
              defaultValue: "Something went wrong!",
            })}
          </h2>
          <p className="text-foreground-600 mb-6 text-sm">
            {t("errorBoundary.description", {
              defaultValue:
                "We're sorry, but something unexpected happened. Please try refreshing the page.",
            })}
          </p>
          <div className="space-y-3">
            <PrimaryButton
              className="w-full"
              icon={<RefreshIcon size={16} />}
              onClick={reset}
            >
              {t("errorBoundary.tryAgain", { defaultValue: "Try again" })}
            </PrimaryButton>
            <button
              className="w-full px-4 py-2 bg-default-100 text-foreground rounded-lg hover:bg-default-200 transition-colors flex items-center justify-center gap-2"
              onClick={() => router.push("/")}
            >
              <HomeIcon size={16} />
              {t("errorBoundary.goToHome", { defaultValue: "Go to Home" })}
            </button>
          </div>
        </div>

        {process.env.NODE_ENV === "development" && (
          <details className="text-left bg-default-100 p-4 rounded-lg text-sm mt-4">
            <summary className="font-semibold cursor-pointer">
              {t("errorBoundary.errorDetails", {
                defaultValue: "Error Details (Dev Mode)",
              })}
            </summary>
            <pre className="mt-2 text-xs text-danger whitespace-pre-wrap break-words">
              {error.message}
              {error.digest && `\n\nDigest: ${error.digest}`}
              {error.stack && `\n\n${error.stack}`}
            </pre>
          </details>
        )}
      </div>
    </div>
  );
}

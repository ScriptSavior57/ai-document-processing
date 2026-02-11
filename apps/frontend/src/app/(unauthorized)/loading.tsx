import LoadingIndicator from "@/components/common/loading-indicator";

/**
 * Loading component for unauthorized routes
 * Automatically wraps pages in the (unauthorized) route group
 * Shown during route transitions for login/auth pages
 */
export default function UnauthorizedLoading() {
  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="flex flex-col items-center space-y-4">
        <LoadingIndicator size="lg" />
        <div className="text-foreground-500">Loading...</div>
      </div>
    </div>
  );
}

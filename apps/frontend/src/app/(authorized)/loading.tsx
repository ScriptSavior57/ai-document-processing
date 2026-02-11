import LoadingIndicator from "@/components/common/loading-indicator";

/**
 * Loading component for authorized routes
 * Automatically wraps pages in the (authorized) route group
 * Shown during route transitions within authenticated areas
 */
export default function AuthorizedLoading() {
  return (
    <div className="flex items-center justify-center min-h-[400px]">
      <div className="flex flex-col items-center space-y-4">
        <LoadingIndicator size="lg" />
        <div className="text-foreground-500">Loading...</div>
      </div>
    </div>
  );
}

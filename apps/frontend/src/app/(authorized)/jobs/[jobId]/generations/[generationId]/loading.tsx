import LoadingIndicator from "@/components/common/loading-indicator";

/**
 * Loading component for job generation routes
 * Automatically wraps pages in the generation route segment
 * Shown during route transitions when loading generation data
 */
export default function GenerationLoading() {
  return (
    <div className="p-6">
      <div className="flex justify-center items-center py-20">
        <div className="flex flex-col items-center space-y-4">
          <LoadingIndicator size="lg" />
          <div className="text-foreground-500">Loading generation data...</div>
        </div>
      </div>
    </div>
  );
}

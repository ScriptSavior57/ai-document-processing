import LoadingIndicator from "@/components/common/loading-indicator";

/**
 * Loading component for job analyze page
 * Automatically shown while server-side data (job and summary) is being fetched
 * This is a Next.js App Router loading.tsx file that wraps the page in Suspense
 */
export default function AnalyzeLoading() {
  return (
    <div className="p-6">
      <div className="flex justify-center items-center py-20">
        <div className="flex flex-col items-center space-y-4">
          <LoadingIndicator size="lg" />
          <div className="text-foreground-500">Loading analysis data...</div>
        </div>
      </div>
    </div>
  );
}

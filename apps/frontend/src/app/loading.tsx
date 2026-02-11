import LoadingIndicator from "@/components/common/loading-indicator";

/**
 * Root loading component
 * Automatically wraps the page.tsx in a React Suspense boundary
 * Shown during initial app load and route transitions
 */
export default function Loading() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-background-white">
      <div className="flex flex-col items-center space-y-4">
        <LoadingIndicator size="lg" />
        <div className="text-foreground-500">Loading...</div>
      </div>
    </div>
  );
}

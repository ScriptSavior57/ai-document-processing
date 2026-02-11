import { Button } from "@heroui/button";
import { useRouter } from "next/navigation";

interface PermissionErrorProps {
  message?: string;
  showHomeButton?: boolean;
}

export default function PermissionError({
  message = "You don't have permission to access this feature. Please contact an administrator.",
  showHomeButton = true,
}: PermissionErrorProps) {
  const router = useRouter();

  return (
    <div className="flex flex-col items-center justify-center min-h-[50vh] p-6 text-center">
      <div className="w-16 h-16 mb-4 rounded-full bg-danger-100 flex items-center justify-center">
        <svg
          className="text-danger"
          fill="none"
          height="32"
          stroke="currentColor"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="2"
          viewBox="0 0 24 24"
          width="32"
          xmlns="http://www.w3.org/2000/svg"
        >
          <circle cx="12" cy="12" r="10" />
          <line x1="12" x2="12" y1="8" y2="12" />
          <line x1="12" x2="12.01" y1="16" y2="16" />
        </svg>
      </div>
      <h2 className="text-xl font-bold mb-2">Permission Denied</h2>
      <p className="text-default-500 mb-4 max-w-md">{message}</p>
      {showHomeButton && (
        <Button
          color="primary"
          variant="flat"
          onClick={() => router.push("/jobs")}
        >
          Return to Dashboard
        </Button>
      )}
    </div>
  );
}

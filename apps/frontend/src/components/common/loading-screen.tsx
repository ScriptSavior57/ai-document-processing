import React from "react";

import { ProcessingCircleIcon } from "@/components/icons";

interface LoadingScreenProps {
  isOpen: boolean;
  title?: string;
  description?: string;
}

export const LoadingScreen: React.FC<LoadingScreenProps> = ({
  isOpen,
  title = "Loading...",
  description,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-[9999] flex items-center justify-center bg-black bg-opacity-50 backdrop-blur-sm">
      <div className="bg-white rounded-lg p-8 shadow-xl max-w-md w-full mx-4">
        <div className="flex flex-col items-center space-y-4">
          {/* Loading Icon */}
          <div className="animate-spin">
            <ProcessingCircleIcon className="text-main-primary" size={48} />
          </div>

          {/* Title */}
          <h3 className="text-lg font-semibold text-text-black text-center">
            {title}
          </h3>

          {/* Description */}
          {description && (
            <p className="text-sm text-text-grey text-center">{description}</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default LoadingScreen;

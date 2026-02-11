import React from "react";

interface LoadingIndicatorProps {
  size?: "sm" | "md" | "lg";
  color?: "primary" | "secondary" | "success" | "warning" | "danger";
}

export default function LoadingIndicator({
  size = "md",
  color = "primary",
}: LoadingIndicatorProps) {
  // Map size to pixel values
  const sizeMap = {
    sm: 16,
    md: 24,
    lg: 36,
  };

  // Map color to actual color values
  const colorMap = {
    primary: "text-primary-500",
    secondary: "text-secondary-500",
    success: "text-success-500",
    warning: "text-warning-500",
    danger: "text-danger-500",
  };

  const pixelSize = sizeMap[size];
  const colorClass = colorMap[color];

  return (
    <div className="flex justify-center">
      <div
        className={`animate-spin ${colorClass}`}
        style={{ width: pixelSize, height: pixelSize }}
      >
        <svg
          fill="none"
          stroke="currentColor"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="2"
          viewBox="0 0 24 24"
          xmlns="http://www.w3.org/2000/svg"
        >
          <circle cx="12" cy="12" opacity="0.25" r="10" />
          <path
            d="M12 2a10 10 0 0 1 10 10"
            opacity="0.75"
            strokeLinecap="round"
          />
        </svg>
      </div>
    </div>
  );
}

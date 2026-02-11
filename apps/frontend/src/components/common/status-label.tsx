import React from "react";

import {
  CheckCircleIcon,
  ErrorCircleIcon,
  ProcessingCircleIcon,
  CheckCircleOutlineIcon,
} from "@/components/icons";

type StatusType = "error" | "complete" | "processing" | "text-only" | "new";

type StatusLabelProps = {
  type: StatusType;
  text: string;
  className?: string;
};

export const StatusLabel = ({
  type,
  text,
  className = "",
}: StatusLabelProps) => {
  const getStatusStyles = () => {
    switch (type) {
      case "error":
        return {
          container: "bg-danger-secondary border-2 border-danger text-danger",
          icon: <ErrorCircleIcon />,
        };
      case "complete":
        return {
          container:
            "bg-main-primary border-2 border-main-primary text-text-white",
          icon: <CheckCircleIcon />,
        };
      case "new":
        return {
          container:
            "bg-background-white border-2 border-green-300 text-green-600",
          icon: <>new_releases</>,
        };
      case "processing":
        return {
          container:
            "bg-background-white border-2 border-main-primary text-main-primary",
          icon: <ProcessingCircleIcon />,
        };
      case "text-only":
        return {
          container: "bg-transparent text-text-grey",
          icon: <CheckCircleOutlineIcon />,
        };
      default:
        return {
          container:
            "bg-background-white border-2 border-border text-text-black",
          icon: <ErrorCircleIcon />,
        };
    }
  };

  const { container, icon } = getStatusStyles();

  // For text-only, use a different layout without pill styling
  if (type === "text-only") {
    return (
      <div
        className={`
          inline-flex items-center
          gap-2
          ${container}
          ${className}
        `}
      >
        <span className="material-icons" style={{ fontSize: "16px" }}>
          {icon}
        </span>
        <span
          className="text-body-m"
          style={{ height: "10px", lineHeight: "10px", fontSize: "10px" }}
        >
          {text}
        </span>
      </div>
    );
  }

  return (
    <div
      className={`
        inline-flex items-center
        w-[82px] h-[24px]
        px-2.5 py-1.5
        rounded-full
        gap-1
        text-xs font-bold
        whitespace-nowrap
        ${container}
        ${className}
      `}
    >
      <span className="material-icons" style={{ fontSize: "16px" }}>
        {icon}
      </span>
      <span style={{ height: "10px", lineHeight: "10px", fontSize: "10px" }}>
        {text}
      </span>
    </div>
  );
};

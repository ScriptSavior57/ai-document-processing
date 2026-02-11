import React from "react";

import { StatusLabel } from "./status-label";

type StatusType = "error" | "complete" | "processing" | "text-only";

type StatusCardProps = {
  icon: React.ReactNode;
  title: string;
  statusType: StatusType;
  statusText: string;
  onClick?: () => void;
  className?: string;
};

export const StatusCard = ({
  icon,
  title,
  statusType,
  statusText,
  onClick,
  className = "",
}: StatusCardProps) => {
  return (
    <div
      className={`
        flex flex-col items-center justify-center
        bg-background-white
        border-2 border-border
        rounded-lg
        hover:border-main-primary
        hover:shadow-md
        transition-all duration-200
        ${onClick ? "cursor-pointer" : ""}
        min-w-[205px]
        ${statusText ? "min-h-[205px]" : "min-h-[160px]"}
        ${className}
      `}
      role="button"
      tabIndex={onClick ? 0 : -1}
      onClick={onClick}
      onKeyDown={(e) => {
        if (onClick && (e.key === "Enter" || e.key === " ")) {
          e.preventDefault();
          onClick();
        }
      }}
    >
      <div className="w-16 h-16 flex items-center justify-center mb-4">
        {icon}
      </div>
      <h3
        className={`text-body-m-bold text-text-black text-center ${statusText ? "mb-3" : "mb-0"}`}
      >
        {title}
      </h3>
      {statusText && <StatusLabel text={statusText} type={statusType} />}
    </div>
  );
};

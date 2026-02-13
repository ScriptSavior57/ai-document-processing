"use client";

import CustomTooltip from "./CustomTooltip";

interface IdWithTooltipProps {
  id: string;
  className?: string;
}

/**
 * 6 characters + ... and tooltip
 */
export default function IdWithTooltip({
  id,
  className = "",
}: IdWithTooltipProps) {
  if (!id) return <span className={className}>—</span>;

  return (
    <CustomTooltip content={id} delay={150}>
      <div className={`cursor-default ${className}`}>
        <span
          className="font-mono text-sm text-gray-700 hover:text-gray-900 transition-colors line-clamp-1"
          style={{ width: "4.5rem" }}
        >
          {id}
        </span>
      </div>
    </CustomTooltip>
  );
}

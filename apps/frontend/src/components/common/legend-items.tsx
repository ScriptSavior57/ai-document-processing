"use client";

import React from "react";
import { useTranslation } from "react-i18next";

export interface LegendItemConfig {
  key: string;
  label: string;
  icon: React.ReactNode;
  color: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}

interface LegendItemsProps {
  items: LegendItemConfig[];
  className?: string;
}

export const LegendItems: React.FC<LegendItemsProps> = ({
  items,
  className = "",
}) => {
  const { t: tCommon } = useTranslation("common");

  if (items.length === 0) {
    return null;
  }

  return (
    <div className={`flex items-center gap-4 ${className}`}>
      <span className="text-body-s-bold text-text-grey">
        {tCommon("show")}:
      </span>
      {items.map((item) => (
        <label key={item.key} className="flex items-center gap-2 text-body-s">
          <input
            checked={item.checked}
            className="w-4 h-4 text-main-primary border-border rounded focus:ring-main-primary"
            type="checkbox"
            onChange={(e) => item.onChange(e.target.checked)}
          />
          <span
            className={`
              flex items-center gap-1 
              text-background-white 
              text-body-s 
              px-2 py-1 
              rounded 
              border-2
            `}
            style={{
              borderColor: item.color,
              backgroundColor: item.color,
            }}
          >
            {item.icon}
            {item.label}
          </span>
        </label>
      ))}
    </div>
  );
};

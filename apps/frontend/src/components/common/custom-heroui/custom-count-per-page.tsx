import React, { useEffect, useState } from "react";
import { Select, SelectItem } from "@heroui/select";
import { useTranslation } from "react-i18next";

type CountPerPageProps = {
  value: string;
  onChange: (value: string) => void;
  className?: string;
  options?: { key: string; label: string; value: string }[];
  debounce?: number;
};

export const CustomCountPerPage = ({
  value,
  onChange,
  className = "",
  options,
  debounce = 500,
}: CountPerPageProps) => {
  const { t } = useTranslation("common");
  const [currentValue, setCurrentValue] = useState(value);

  const defaultOptions = [
    { key: "10", label: t("count10"), value: "10" },
    { key: "20", label: t("count20"), value: "20" },
    { key: "50", label: t("count50"), value: "50" },
    { key: "100", label: t("count100"), value: "100" },
  ];

  const finalOptions = options || defaultOptions;

  useEffect(() => {
    setCurrentValue(value);
  }, [value]);

  useEffect(() => {
    const handler = setTimeout(() => {
      if (currentValue !== value) {
        onChange(currentValue);
      }
    }, debounce);

    return () => clearTimeout(handler);
  }, [currentValue, debounce, onChange, value]);

  const selectClassNames = {
    trigger:
      "h-[48px] border bg-background-white rounded-lg text-body-s w-full focus-within:border-main-primary",
    value: "text-text-black",
    popoverContent: "p-0",
  };

  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <span className="text-sm text-text-black whitespace-nowrap">
        {t("itemsToDisplay")}:
      </span>
      <div className="w-[112px]">
        <Select
          aria-label="Items per page"
          classNames={selectClassNames}
          selectedKeys={currentValue ? [currentValue] : []}
          onSelectionChange={(keys) => {
            const selectedValue = Array.from(keys as Set<string>)[0];

            if (selectedValue) {
              setCurrentValue(selectedValue);
            }
          }}
        >
          {finalOptions.map((option) => (
            <SelectItem key={option.key}>{option.label}</SelectItem>
          ))}
        </Select>
      </div>
    </div>
  );
};

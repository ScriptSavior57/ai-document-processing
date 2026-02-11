import React from "react";
import { Select, SelectItem } from "@heroui/react";
import { useTranslation } from "react-i18next";

type SelectOption = {
  key: string;
  label: string;
  value: string;
};

type SelectVariant = "default" | "error";

type CustomMultiSelectProps = {
  label: string;
  placeholder?: string;
  required?: boolean;
  variant?: SelectVariant;
  errorMessage?: string;
  options: SelectOption[];
  value?: string[];
  onSelectionChange?: (values: string[]) => void;
  className?: string;
};

export const CustomMultiSelect = ({
  label,
  placeholder,
  required = false,
  variant = "default",
  errorMessage,
  options,
  value = [],
  onSelectionChange,
  className = "",
}: CustomMultiSelectProps) => {
  const { t } = useTranslation("common");

  const defaultPlaceholder = placeholder || t("selectOptions");

  const selectId = React.useId();
  const labelId = `${selectId}-label`;

  const handleSelectionChange = (keys: any) => {
    const selectedValues = Array.from(keys as Set<string>);

    onSelectionChange?.(selectedValues);
  };

  return (
    <div className={`w-[528px] flex flex-col gap-2 ${className}`}>
      <label className="text-body-m text-text-black" id={labelId}>
        {label}
        {required && <span className="text-danger ml-1">*</span>}
      </label>

      <Select
        aria-labelledby={labelId}
        className="w-full"
        classNames={{
          trigger:
            "h-[48px] border bg-background-white rounded-lg text-body-s focus-within:border-main-primary flex items-center",
          innerWrapper: "flex-1 overflow-hidden",
          value: "truncate pr-4 text-text-black",
          listbox: "bg-background-white max-h-60 overflow-auto",
          popoverContent: "w-full min-w-[200px]",
        }}
        color={variant === "error" ? "danger" : "default"}
        placeholder={defaultPlaceholder}
        selectedKeys={new Set(value)}
        selectionMode="multiple"
        onSelectionChange={handleSelectionChange}
      >
        {options.map((option) => (
          <SelectItem key={option.key} textValue={option.label}>
            {option.label}
          </SelectItem>
        ))}
      </Select>

      {variant === "error" && errorMessage && (
        <div className="flex items-center gap-1 mt-1">
          <span className="text-danger text-body-s">⚠</span>
          <span className="text-danger text-body-s">{errorMessage}</span>
        </div>
      )}
    </div>
  );
};

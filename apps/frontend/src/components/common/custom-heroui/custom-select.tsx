import React from "react";
import { Select, SelectItem } from "@heroui/select";
import { useTranslation } from "react-i18next";

type SelectOption = {
  key: string;
  label: string;
  value: string;
};

type SelectVariant = "default" | "error" | "disabled";

type CustomSelectProps = {
  label: string;
  placeholder?: string;
  required?: boolean;
  variant?: SelectVariant;
  errorMessage?: string;
  options: SelectOption[];
  value?: string;
  onSelectionChange?: (value: string) => void;
  className?: string;
  dropdownClassName?: string;
};

export const CustomSelect = ({
  label,
  placeholder,
  required = false,
  variant = "default",
  errorMessage,
  options,
  value,
  onSelectionChange,
  className = "",
  dropdownClassName = "",
}: CustomSelectProps) => {
  const { t } = useTranslation("common");

  const defaultPlaceholder = placeholder || t("selectOption");

  const getSelectClassNames = () => {
    const baseClasses = {
      trigger: "h-[48px] border bg-background-white rounded-lg text-body-s",
      value: "text-text-black",
      placeholder: "text-text-disabled",
      listbox: "bg-background-white border border-border rounded-lg shadow-lg",
      popoverContent: `p-0 ${dropdownClassName || ""}`,
    };

    switch (variant) {
      case "error":
        return {
          ...baseClasses,
          trigger:
            "h-[48px] border border-danger bg-background-white rounded-lg text-body-s",
        };
      case "disabled":
        return {
          ...baseClasses,
          trigger:
            "h-[48px] border border-border bg-background-disabled rounded-lg text-body-s",
          value: "text-text-disabled",
        };
      default:
        return {
          ...baseClasses,
          trigger:
            "h-[48px] border border-border bg-background-white rounded-lg text-body-s focus:border-main-primary",
        };
    }
  };

  return (
    <div className={`w-[528px] flex flex-col gap-2 ${className}`}>
      <label className="text-body-m text-text-black">
        {label}
        {required && <span className="text-danger ml-1">*</span>}
      </label>

      <Select
        classNames={getSelectClassNames()}
        isDisabled={variant === "disabled"}
        placeholder={defaultPlaceholder}
        selectedKeys={value ? [value] : []}
        onSelectionChange={(keys: any) => {
          const selectedValue = Array.from(keys as Set<string>)[0];

          onSelectionChange?.(selectedValue);
        }}
      >
        {options.map((option) => (
          <SelectItem key={option.key}>{option.label}</SelectItem>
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

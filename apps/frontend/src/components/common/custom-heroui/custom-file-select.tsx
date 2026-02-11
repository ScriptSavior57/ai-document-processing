import React from "react";
import { Select, SelectItem } from "@heroui/select";
import { useTranslation } from "react-i18next";

type SelectOption = {
  key: string;
  label: string;
  value: string;
};

type SelectVariant = "default" | "error" | "disabled";

type CustomFileSelectProps = {
  label: string;
  placeholder?: string;
  required?: boolean;
  variant?: SelectVariant;
  errorMessage?: string;
  options: SelectOption[];
  value?: string[];
  onSelectionChange?: (value: string[]) => void;
  className?: string;
};

const FileChip = ({
  label,
  onRemove,
}: {
  label: string;
  onRemove: (e: React.MouseEvent | React.KeyboardEvent) => void;
}) => {
  const handleRemoveClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    onRemove(e);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      e.stopPropagation();
      onRemove(e);
    }
  };

  return (
    <div className="inline-flex items-center gap-2 bg-background-secondary px-2 py-1 rounded-full border border-border">
      <div className="w-5 h-5 bg-main-primary rounded flex items-center justify-center shrink-0">
        <span className="text-background-white text-xs font-bold">📄</span>
      </div>
      <span className="text-body-s text-text-black truncate">{label}</span>
      <div
        aria-label={`Remove ${label}`}
        className="text-text-grey hover:text-text-black transition-colors cursor-pointer flex items-center justify-center w-5 h-5"
        role="button"
        tabIndex={0}
        onClick={handleRemoveClick}
        onKeyDown={handleKeyDown}
      >
        <span className="text-lg leading-none">×</span>
      </div>
    </div>
  );
};

export const CustomFileSelect = ({
  label,
  placeholder,
  required = false,
  variant = "default",
  errorMessage,
  options,
  value = [],
  onSelectionChange,
  className = "",
}: CustomFileSelectProps) => {
  const { t } = useTranslation("common");

  const defaultPlaceholder = placeholder || t("selectFile");

  const getSelectClassNames = () => {
    const baseClasses = {
      trigger:
        "h-auto min-h-[48px] border bg-background-white rounded-lg text-body-s",
      value: "text-text-black flex flex-wrap gap-1",
      placeholder: "text-text-disabled",
      listbox: "bg-background-white border border-border rounded-lg shadow-lg",
      popoverContent: "p-0 min-w-[528px]",
    };

    switch (variant) {
      case "error":
        return {
          ...baseClasses,
          trigger:
            "h-auto min-h-[48px] border border-danger bg-background-white rounded-lg text-body-s",
        };
      case "disabled":
        return {
          ...baseClasses,
          trigger:
            "h-auto min-h-[48px] border border-border bg-background-disabled rounded-lg text-body-s",
          value: "text-text-disabled",
        };
      default:
        return {
          ...baseClasses,
          trigger:
            "h-auto min-h-[48px] border border-border bg-background-white rounded-lg text-body-s focus:border-main-primary",
        };
    }
  };

  const handleRemove = (keyToRemove: string) => {
    const newValue = value.filter((key) => key !== keyToRemove);

    onSelectionChange?.(newValue);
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
        renderValue={(items) => {
          if (items.length === 0) {
            return (
              <span className="text-text-disabled">{defaultPlaceholder}</span>
            );
          }

          return (
            <div className="flex flex-wrap gap-1 p-2">
              {items.map((item) => (
                <FileChip
                  key={item.key}
                  label={item.textValue || ""}
                  onRemove={() => handleRemove(item.key as string)}
                />
              ))}
            </div>
          );
        }}
        selectedKeys={value}
        selectionMode="multiple"
        onSelectionChange={(keys) => {
          const selectedValues = Array.from(keys as Set<string>);

          onSelectionChange?.(selectedValues);
        }}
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

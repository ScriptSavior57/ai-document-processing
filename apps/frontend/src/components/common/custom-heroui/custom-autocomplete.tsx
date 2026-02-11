import React from "react";
import { Autocomplete, AutocompleteItem } from "@heroui/react";
import { useTranslation } from "react-i18next";

type AutocompleteOption = {
  key: string;
  label: string;
  value: string;
};

type AutocompleteVariant = "default" | "error" | "disabled";

type CustomAutocompleteProps = {
  label: string;
  placeholder?: string;
  required?: boolean;
  variant?: AutocompleteVariant;
  errorMessage?: string;
  options: AutocompleteOption[];
  value?: string;
  filterText?: string;
  onSelectionChange?: (value: string | null) => void;
  className?: string;
};

export const CustomAutocomplete = ({
  label,
  placeholder,
  required = false,
  variant = "default",
  errorMessage,
  options,
  value,
  onSelectionChange,
  className = "",
}: CustomAutocompleteProps) => {
  const { t } = useTranslation("common");

  const defaultPlaceholder = placeholder || t("selectFile");

  const getAutocompleteClassNames = () => {
    const baseClasses = {
      input: "text-body-s text-text-black placeholder:text-text-disabled",
      inputWrapper: "h-[48px] border bg-background-white rounded-lg",
      listbox:
        "bg-background-white border border-border rounded-lg shadow-lg max-h-[200px] overflow-auto",
      popoverContent: "p-0 min-w-[528px]",
    };

    switch (variant) {
      case "error":
        return {
          ...baseClasses,
          inputWrapper:
            "h-[48px] border border-danger bg-background-white rounded-lg",
        };
      case "disabled":
        return {
          ...baseClasses,
          input:
            "text-body-s text-text-disabled placeholder:text-text-disabled",
          inputWrapper:
            "h-[48px] border border-border bg-background-disabled rounded-lg",
        };
      default:
        return {
          ...baseClasses,
          inputWrapper:
            "h-[48px] border border-border bg-background-white rounded-lg focus-within:border-main-primary",
        };
    }
  };

  return (
    <div className={`w-[528px] flex flex-col gap-2 ${className}`}>
      <label className="text-body-m text-text-black">
        {label}
        {required && <span className="text-danger ml-1">*</span>}
      </label>

      <Autocomplete
        classNames={getAutocompleteClassNames()}
        isDisabled={variant === "disabled"}
        menuTrigger="input"
        placeholder={defaultPlaceholder}
        selectedKey={value}
        onSelectionChange={(key: string | number | null) => {
          onSelectionChange?.(key as string | null);
        }}
      >
        {options.map((option) => (
          <AutocompleteItem key={option.key} textValue={option.label}>
            {option.label}
          </AutocompleteItem>
        ))}
      </Autocomplete>

      <div className="flex items-center gap-1 text-text-grey text-body-s">
        <span className="w-4 h-4 rounded-full bg-text-grey text-background-white text-xs flex items-center justify-center">
          i
        </span>
        <span>{t("filterByTyping")}</span>
      </div>

      {variant === "error" && errorMessage && (
        <div className="flex items-center gap-1 mt-1">
          <span className="text-danger text-body-s">⚠</span>
          <span className="text-danger text-body-s">{errorMessage}</span>
        </div>
      )}
    </div>
  );
};

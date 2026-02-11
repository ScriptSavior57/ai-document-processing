import React from "react";
import { Textarea } from "@heroui/input";

type TextareaVariant = "default" | "error" | "disabled";

type CustomTextareaProps = {
  label: string;
  placeholder?: string;
  required?: boolean;
  variant?: TextareaVariant;
  errorMessage?: string;
  value?: string;
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void;
  rows?: number;
  className?: string;
};

export const CustomTextarea = ({
  label,
  placeholder = "",
  required = false,
  variant = "default",
  errorMessage,
  value,
  onChange,
  rows = 4,
  className = "",
}: CustomTextareaProps) => {
  const getTextareaClassNames = () => {
    const baseClasses = {
      input:
        "text-body-s text-text-black placeholder:text-text-disabled align-top p-1",
      inputWrapper:
        "min-h-[120px] border bg-background-white rounded-lg items-start",
      label: "text-body-m text-text-black",
    };

    switch (variant) {
      case "error":
        return {
          ...baseClasses,
          input:
            "text-body-s text-text-black placeholder:text-text-disabled align-top p-1",
          inputWrapper:
            "min-h-[120px] border border-danger bg-background-white rounded-lg items-start",
        };
      case "disabled":
        return {
          ...baseClasses,
          input:
            "text-body-s text-text-disabled placeholder:text-text-disabled align-top p-1",
          inputWrapper:
            "min-h-[120px] border border-border bg-background-disabled rounded-lg items-start",
        };
      default:
        return {
          ...baseClasses,
          inputWrapper:
            "min-h-[120px] border border-border bg-background-white focus-within:border-main-primary rounded-lg items-start",
        };
    }
  };

  return (
    <div className={`w-[528px] flex flex-col gap-2 ${className}`}>
      <label className="text-body-m text-text-black">
        {label}
        {required && <span className="text-danger ml-1">*</span>}
      </label>

      <Textarea
        classNames={getTextareaClassNames()}
        isDisabled={variant === "disabled"}
        isInvalid={false}
        minRows={rows}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
      />

      {variant === "error" && errorMessage && (
        <div className="flex items-center gap-1 mt-1">
          <span className="text-danger text-body-s">⚠</span>
          <span className="text-danger text-body-s">{errorMessage}</span>
        </div>
      )}
    </div>
  );
};

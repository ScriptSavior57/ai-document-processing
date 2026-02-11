import React from "react";
import { Input } from "@heroui/input";

type InputVariant = "default" | "error" | "disabled";

type CustomInputProps = {
  label: string;
  placeholder?: string;
  required?: boolean;
  variant?: InputVariant;
  errorMessage?: string;
  value?: string;
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void;
  type?: "text" | "email" | "password";
  className?: string;
};

export const CustomInput = ({
  label,
  placeholder = "",
  required = false,
  variant = "default",
  errorMessage,
  value,
  onChange,
  type = "text",
  className = "",
}: CustomInputProps) => {
  const getInputClassNames = () => {
    const baseClasses = {
      input: "text-body-s  text-text-black placeholder:text-text-disabled",
      inputWrapper: "h-[48px] border bg-background-white rounded-lg",
      label: "text-body-m text-text-black",
    };

    switch (variant) {
      case "error":
        return {
          ...baseClasses,
          input: "text-body-s text-text-black placeholder:text-text-disabled",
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
            "h-[48px] border border-border bg-background-white focus-within:border-main-primary rounded-lg",
        };
    }
  };

  return (
    <div className={`w-[528px] flex flex-col gap-2 ${className}`}>
      <label className="text-body-m text-text-black">
        {label}
        {required && <span className="text-danger ml-1">*</span>}
      </label>

      <Input
        classNames={getInputClassNames()}
        isDisabled={variant === "disabled"}
        isInvalid={false}
        placeholder={placeholder}
        type={type}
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

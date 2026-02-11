import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

type CustomSearchBarProps = {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  className?: string;
  debounce?: number;
};

const SearchIcon = () => (
  <svg
    className="h-5 w-5 text-text-disabled"
    fill="none"
    stroke="currentColor"
    viewBox="0 0 24 24"
  >
    <path
      d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth={2}
    />
  </svg>
);

export const CustomSearchBar = ({
  value,
  onChange,
  placeholder,
  className = "",
  debounce = 500,
}: CustomSearchBarProps) => {
  const { t } = useTranslation("common");
  const [inputValue, setInputValue] = useState(value);

  const defaultPlaceholder = placeholder || t("search");

  useEffect(() => {
    setInputValue(value);
  }, [value]);

  useEffect(() => {
    const handler = setTimeout(() => {
      if (inputValue !== value) {
        onChange(inputValue);
      }
    }, debounce);

    return () => {
      clearTimeout(handler);
    };
  }, [inputValue, debounce, onChange, value]);

  return (
    <div className={`relative w-full max-w-[340px] h-[48px] ${className}`}>
      <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
        <SearchIcon />
      </div>
      <input
        className="w-full h-full pl-11 pr-4 bg-background-white border border-border rounded-lg text-body-s text-text-black placeholder:text-text-disabled focus:outline-none focus:ring-2 focus:ring-main-primary"
        placeholder={defaultPlaceholder}
        type="text"
        value={inputValue}
        onChange={(e) => setInputValue(e.target.value)}
      />
    </div>
  );
};

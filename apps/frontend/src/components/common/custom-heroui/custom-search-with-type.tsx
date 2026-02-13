import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

type SearchType = "jobNumber" | "name";

type CustomSearchWithTypeProps = {
  value: string;
  searchType: SearchType;
  onChange: (value: string) => void;
  onSearchTypeChange: (type: SearchType) => void;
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

export const CustomSearchWithType = ({
  value,
  searchType,
  onChange,
  onSearchTypeChange,
  className = "",
  debounce = 500,
}: CustomSearchWithTypeProps) => {
  const { t } = useTranslation(["common", "jobs"]);
  const [inputValue, setInputValue] = useState(value);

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
    <div className={`flex flex-row items-center gap-4 ${className}`}>
      {/* Search Input */}
      <div className="relative w-full max-w-[340px] h-[48px]">
        <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
          <SearchIcon />
        </div>
        <input
          className="w-full h-full pl-11 pr-4 bg-background-white border border-border rounded-lg text-body-s text-text-black placeholder:text-text-disabled focus:outline-none focus:ring-2 focus:ring-main-primary"
          placeholder={
            searchType === "jobNumber"
              ? `${t("searchByJobNumber", { ns: "jobs" })}...`
              : `${t("searchByJobName", { ns: "jobs" })}...`
          }
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
        />
      </div>

      {/* Search Type Selection */}
      <div className="flex gap-4 p-2 bg-gray-50 rounded-md whitespace-nowrap">
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            checked={searchType === "jobNumber"}
            className="w-4 h-4 text-blue-600 bg-gray-100 border-gray-300"
            name="searchType"
            type="radio"
            value="jobNumber"
            onChange={(e) => onSearchTypeChange(e.target.value as SearchType)}
          />
          <span className="text-sm font-medium text-gray-900">
            {t("searchByJobNumber", { ns: "jobs" }) || "Job Number"}
          </span>
        </label>
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            checked={searchType === "name"}
            className="w-4 h-4 text-blue-600 bg-gray-100 border-gray-300"
            name="searchType"
            type="radio"
            value="name"
            onChange={(e) => onSearchTypeChange(e.target.value as SearchType)}
          />
          <span className="text-sm font-medium text-gray-900">
            {t("searchByJobName", { ns: "jobs" }) || "Name"}
          </span>
        </label>
      </div>
    </div>
  );
};

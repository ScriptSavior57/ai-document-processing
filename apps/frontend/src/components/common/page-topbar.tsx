"use client";

import React, { useEffect, useRef, useState } from "react";
import { Button } from "@heroui/button";
import { Input } from "@heroui/input";
import { useTranslation } from "react-i18next";
import { Plus, Search } from "lucide-react";

type PageTopbarProps = {
  labelNew?: string;
  placeholderSearch?: string;
  onNew?: () => void;
  onSearch?: (value: string) => void;
};

export default function PageTopbar(props: PageTopbarProps) {
  const { t } = useTranslation();
  const [keyword, setKeyword] = useState<string>("");
  const [, setDebouncedKeyword] = useState<string>("");
  const isFirstRender = useRef(true);

  const handleNew = () => {
    if (props.onNew) {
      props.onNew();
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setKeyword(e.target.value);
    if (e.target.value === "") {
      if (props.onSearch) {
        props.onSearch("");
      }
    }
  };

  useEffect(() => {
    if (isFirstRender.current) {
      isFirstRender.current = false;

      return;
    }

    const timeout = setTimeout(() => {
      setDebouncedKeyword(keyword);
      if (keyword && props.onSearch) {
        props.onSearch(keyword);
      }
    }, 500);

    return () => clearTimeout(timeout);
  }, [keyword]);

  return (
    <div className="flex items-center justify-between mb-4 gap-3">
      <Button color="primary" onPress={handleNew}>
        <Plus />
        {t("new")}
      </Button>
      <Input
        isClearable
        className="max-w-[300]"
        placeholder={t("search")}
        startContent={<Search />}
        value={keyword}
        onChange={handleChange}
        onClear={() => {
          setKeyword("");
          if (props.onSearch) {
            props.onSearch("");
          }
        }}
      />
    </div>
  );
}

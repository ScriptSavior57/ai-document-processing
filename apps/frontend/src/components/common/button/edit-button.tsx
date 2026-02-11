import React from "react";
import { useTranslation } from "react-i18next";

type EditButtonProps = {
  onClick?: () => void;
  className?: string;
} & React.ButtonHTMLAttributes<HTMLButtonElement>;

export const EditButton = ({
  onClick,
  className = "",
  ...props
}: EditButtonProps) => {
  const { t } = useTranslation("common");

  return (
    <button
      className={`
        flex items-center justify-center
        w-[69px] h-[32px]
        px-2
        rounded-lg
        gap-1
        text-main-primary
        bg-background-white
        border-2 border-main-primary
        hover:text-text-grey hover:border-main-disabled
        cursor-pointer
        transition-all duration-200
        ${className}
      `}
      onClick={onClick}
      {...props}
    >
      <span className="material-icons" style={{ fontSize: "16px" }}>
        edit
      </span>
      <span className="text-button-s-bold whitespace-nowrap">{t("edit")}</span>
    </button>
  );
};

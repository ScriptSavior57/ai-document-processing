import React from "react";

type PrimaryButtonProps = {
  children: React.ReactNode;
  onClick?: () => void;
  className?: string;
  icon?: React.ReactNode;
} & React.ButtonHTMLAttributes<HTMLButtonElement>;

export const PrimaryButton = ({
  children,
  onClick,
  className = "",
  icon,
  ...props
}: PrimaryButtonProps) => {
  return (
    <button
      className={`
        flex items-center justify-center
        h-[52px]
        px-[17px]
        bg-main-primary
        border-2 border-main-primary
        text-text-white
        rounded-lg
        text-button-m-bold
        gap-2.5
        hover:bg-background-white hover:border-main-primary hover:text-main-primary
        transition-all duration-200
        disabled:bg-text-disabled disabled:border-text-disabled disabled:text-text-white disabled:cursor-not-allowed
        ${className}
      `}
      onClick={onClick}
      {...props}
    >
      {icon && <span className="flex items-center justify-center">{icon}</span>}
      <span>{children}</span>
    </button>
  );
};

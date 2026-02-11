import React from "react";

type TertiaryButtonProps = {
  children: React.ReactNode;
  onClick?: () => void;
  className?: string;
  icon?: React.ReactNode;
} & React.ButtonHTMLAttributes<HTMLButtonElement>;

export const TertiaryButton = ({
  children,
  onClick,
  className = "",
  icon,
  ...props
}: TertiaryButtonProps) => {
  return (
    <button
      className={`
        flex items-center justify-center
        h-[52px]
        px-[17px]
        bg-gray-500
        border-2 border-gray-500
        text-text-white
        rounded-lg
        text-button-m-bold
        gap-2.5
        hover:bg-background-white hover:border-gray-500 hover:text-gray-500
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

import React from "react";

type SecondaryButtonProps = {
  children: React.ReactNode;
  onClick?: () => void;
  className?: string;
  icon?: React.ReactNode;
} & React.ButtonHTMLAttributes<HTMLButtonElement>;

export const SecondaryButton = ({
  children,
  onClick,
  className = "",
  icon,
  ...props
}: SecondaryButtonProps) => {
  return (
    <button
      className={`
        flex items-center justify-center
        h-[52px]
        px-[17px]
        bg-main-secondary
        border-2 border-main-secondary
        text-text-white
        rounded-lg
        text-button-m-bold
        gap-2.5
        hover:bg-main-disabled hover:border-main-primary hover:text-main-primary
        transition-all duration-20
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

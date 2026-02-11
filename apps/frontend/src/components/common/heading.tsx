import React from "react";

type HeadingProps = {
  title: string;
  icon?: React.ReactNode;
  className?: string;
};

export const Heading = ({ title, icon, className = "" }: HeadingProps) => {
  const textColorClass =
    className.match(/text-\w+-?\w*/)?.[0] || "text-text-black";
  const otherClasses = className.replace(/text-\w+-?\w*/, "").trim();

  return (
    <div className={`flex items-center gap-3 ${otherClasses}`}>
      {icon && (
        <div className="w-[36px] h-[36px] flex items-center justify-center">
          {icon}
        </div>
      )}
      <div className="w-[144px] h-[30px] flex items-center">
        <h1 className={`text-heading-h3 ${textColorClass} whitespace-nowrap`}>
          {title}
        </h1>
      </div>
    </div>
  );
};

"use client";

import React, { useState, useEffect, ReactNode } from "react";

interface CustomTooltipProps {
  content: string;
  children: ReactNode;
  className?: string;
  delay?: number;
}

/**
 * Tooltip with effect
 */
export default function CustomTooltip({
  content,
  children,
  className = "",
  delay = 200,
}: CustomTooltipProps) {
  const [isHovered, setIsHovered] = useState(false);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const [showTooltip, setShowTooltip] = useState(false);

  // Track mouse position
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      setMousePos({ x: e.clientX, y: e.clientY });
    };

    if (isHovered) {
      window.addEventListener("mousemove", handleMouseMove);
    }

    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, [isHovered]);

  // Delayed display handling
  useEffect(() => {
    let timeoutId: NodeJS.Timeout;

    if (isHovered) {
      timeoutId = setTimeout(() => {
        setShowTooltip(true);
      }, delay);
    } else {
      setShowTooltip(false);
    }

    return () => {
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
    };
  }, [isHovered, delay]);

  if (!content) {
    return <>{children}</>;
  }

  return (
    <div
      className={`relative ${className}`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      {children}

      {/* Custom Tooltip */}
      {showTooltip && (
        <div
          className="fixed z-50 pointer-events-none"
          style={{
            left: mousePos.x + 15,
            top: mousePos.y - 10,
            transform: "translate(0, -100%)",
          }}
        >
          <div
            className={`
              bg-white
              text-gray-800 text-xs font-normal
              px-2 py-1 rounded-lg 
              shadow-lg border border-gray-600
              max-w-xs break-words
              animate-in fade-in-0 zoom-in-95 duration-200
              backdrop-blur-sm
            `}
          >
            <div className="relative">{content}</div>
          </div>
        </div>
      )}
    </div>
  );
}

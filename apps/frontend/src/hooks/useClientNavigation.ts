"use client";

import { useRouter } from "next/navigation";
import { useCallback } from "react";

/**
 * Custom hook for ensuring client-side navigation without page refresh
 */
export const useClientNavigation = () => {
  const router = useRouter();

  const navigate = useCallback(
    (href: string, options?: { replace?: boolean }) => {
      // Ensure we're doing client-side navigation
      if (options?.replace) {
        router.replace(href);
      } else {
        router.push(href);
      }
    },
    [router],
  );

  const handleLinkClick = useCallback(
    (href: string, event: React.MouseEvent) => {
      // Prevent default browser navigation
      event.preventDefault();

      // Check if it's a modifier key click (ctrl, cmd, etc.)
      if (event.ctrlKey || event.metaKey || event.shiftKey) {
        // Allow default behavior for modifier key clicks (open in new tab, etc.)
        window.open(href, "_blank");

        return;
      }

      // Perform client-side navigation
      navigate(href);
    },
    [navigate],
  );

  return {
    navigate,
    handleLinkClick,
  };
};

"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

/**
 * Root page redirects to /jobs
 * Maintains backward compatibility for old links
 */
export default function RootPage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/jobs");
  }, [router]);

  return null;
}

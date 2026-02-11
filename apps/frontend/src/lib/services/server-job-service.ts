import type {
  JobDetailedResponseType,
  JobSummaryResponseType,
} from "@/types/job-types";

import { cookies } from "next/headers";

import { BACKEND_URL, COOKIE_NAME } from "@/lib/config/vars";

/**
 * Server-side helper to fetch job data
 */
export async function getJobServer(
  jobId: string,
): Promise<JobDetailedResponseType | null> {
  try {
    const cookieStore = await cookies();
    const meCookie = cookieStore.get(COOKIE_NAME);

    if (!meCookie) {
      return null;
    }

    const parsed = JSON.parse(meCookie.value);
    const accessToken = parsed.accessToken;

    const response = await fetch(`${BACKEND_URL}/jobs/${jobId}?expand=true`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      cache: "no-store", // Always fetch fresh data
    });

    if (!response.ok) {
      if (response.status === 401 || response.status === 403) {
        return null;
      }
      throw new Error(`Failed to fetch job: ${response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    console.error("Error fetching job on server:", error);

    return null;
  }
}

/**
 * Server-side helper to fetch summary data
 */
export async function getSummaryDataServer(
  jobId: string,
): Promise<JobSummaryResponseType | null> {
  try {
    const cookieStore = await cookies();
    const meCookie = cookieStore.get(COOKIE_NAME);

    if (!meCookie) {
      return null;
    }

    const parsed = JSON.parse(meCookie.value);
    const accessToken = parsed.accessToken;

    const response = await fetch(`${BACKEND_URL}/jobs/${jobId}/summary`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      cache: "no-store", // Always fetch fresh data
    });

    if (!response.ok) {
      // Summary may not exist yet, which is expected for the analyze page
      if (response.status === 404) {
        return null;
      }
      if (response.status === 401 || response.status === 403) {
        return null;
      }

      // Don't throw for other errors, just return null
      return null;
    }

    return await response.json();
  } catch (error) {
    // Summary may not exist yet, which is expected for the analyze page
    console.log(
      "Summary data not available (expected for analyze page)",
      error,
    );

    return null;
  }
}

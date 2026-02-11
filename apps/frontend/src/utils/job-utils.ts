import { jobService } from "@/lib/services/job-service";

const firstGenerationCache: Map<string, string | null> = new Map();

export async function getFirstGenerationId(
  jobId: string,
): Promise<string | null> {
  if (!jobId) return null;
  if (firstGenerationCache.has(jobId))
    return firstGenerationCache.get(jobId) as string | null;

  try {
    const response = await jobService.getJobs({
      countPerPage: 1,
      search: jobId,
      searchType: "id",
      expand: true,
    });

    const job =
      response.items && response.items.length > 0 ? response.items[0] : null;
    const generationId =
      job?.generations && job.generations.length > 0
        ? job.generations[0].id
        : null;

    firstGenerationCache.set(jobId, generationId);

    return generationId;
  } catch {
    firstGenerationCache.set(jobId, null);

    return null;
  }
}

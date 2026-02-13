/**
 * Formatter functions for ID display
 */

/**
 * Truncates ID to 6 characters + ... format
 * @param id - Original ID string
 * @returns Truncated ID string
 */
export const truncateId = (id: string): string => {
  if (!id) return "";
  if (id.length <= 6) return id;

  return id.substring(0, 6) + "...";
};

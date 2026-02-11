/**
 * Download Service
 * Handles file downloads, especially thumbnail images from job storage
 */

import api from "./_api";

export interface ThumbnailDownloadOptions {
  thumbnailPath: string;
  openInNewTab?: boolean;
}

export interface ParsedThumbnailPath {
  jobId: string;
  type: string;
  fileId: string;
  fileName: string;
}

class DownloadService {
  /**
   * Parse thumbnail path to extract components
   * @param thumbnailPath - Path like "P00000/extracted/equipments/thumbnails/00001033.png"
   * @returns Parsed components
   */
  private parseThumbnailPath(thumbnailPath: string): ParsedThumbnailPath {
    const pathParts = thumbnailPath.split("/");

    if (pathParts.length < 5) {
      throw new Error(`Invalid thumbnail path format: ${thumbnailPath}`);
    }

    const jobId = pathParts[0];
    const type = pathParts[2]; // "equipments", "drawings", "rooms", "figures"
    const fileName = pathParts[4]; // "00001033.png"
    const fileId = fileName.replace(".png", ""); // "00001033"

    // Validate type
    const validTypes = ["equipments", "drawings", "rooms", "figures"];

    if (!validTypes.includes(type)) {
      throw new Error(
        `Invalid thumbnail type: ${type}. Must be one of: ${validTypes.join(", ")}`,
      );
    }

    return {
      jobId,
      type,
      fileId,
      fileName,
    };
  }

  /**
   * Construct the job thumbnail download URL
   * @param parsedPath - Parsed thumbnail path components
   * @returns Download URL
   */
  private constructDownloadUrl(parsedPath: ParsedThumbnailPath): string {
    return `/jobs/${parsedPath.jobId}/file/${parsedPath.type}/${parsedPath.fileId}`;
  }

  /**
   * Download thumbnail image
   * @param options - Download options including thumbnail path
   */
  public async downloadThumbnail(
    options: ThumbnailDownloadOptions,
  ): Promise<void> {
    try {
      const parsedPath = this.parseThumbnailPath(options.thumbnailPath);
      const downloadUrl = this.constructDownloadUrl(parsedPath);

      console.log("Downloading thumbnail from:", downloadUrl);

      // Make authenticated API call using the centralized api instance
      const response = await api.get(downloadUrl, {
        responseType: "blob",
      });

      // Get the blob from response
      const blob = response.data;

      if (options.openInNewTab === true) {
        // Optional behavior: open in new tab for preview
        const url = URL.createObjectURL(blob);

        window.open(url, "_blank");
        // Clean up the blob URL after a short delay
        setTimeout(() => URL.revokeObjectURL(url), 100);
      } else {
        // Default behavior: trigger automatic download
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");

        a.href = url;
        a.download = parsedPath.fileName;
        a.style.display = "none";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      }
    } catch (error) {
      console.error("Failed to download thumbnail:", error);
      throw error;
    }
  }

  /**
   * Check if thumbnail path is valid format
   * @param thumbnailPath - Path to validate
   * @returns Whether path is valid
   */
  public isValidThumbnailPath(thumbnailPath: string): boolean {
    try {
      this.parseThumbnailPath(thumbnailPath);

      return true;
    } catch {
      return false;
    }
  }

  /**
   * Get download URL without triggering download
   * @param thumbnailPath - Thumbnail path
   * @returns Download URL
   */
  public getDownloadUrl(thumbnailPath: string): string {
    const parsedPath = this.parseThumbnailPath(thumbnailPath);

    return this.constructDownloadUrl(parsedPath);
  }

  /**
   * Get thumbnail image as a Blob
   * @param thumbnailPath - Thumbnail path
   * @returns Image blob
   */
  public async getThumbnailBlob(thumbnailPath: string): Promise<Blob> {
    try {
      const parsedPath = this.parseThumbnailPath(thumbnailPath);
      const downloadUrl = this.constructDownloadUrl(parsedPath);

      console.log("Fetching thumbnail blob from:", downloadUrl);

      const response = await api.get(downloadUrl, {
        responseType: "blob",
      });

      return response.data;
    } catch (error) {
      console.error("Failed to fetch thumbnail blob:", error);
      throw error;
    }
  }
}

// Export singleton instance
export const downloadService = new DownloadService();

// Export types for use in components

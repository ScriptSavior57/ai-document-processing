"use client";

import type {
  BuildingUpdateRequestType,
  BuildingExpandResponseType,
  BuildingCreateRequestType,
} from "@/types/building-types";
import type { JobResponseType } from "@/types/job-types";

import { useState, useEffect, FormEvent } from "react";
import { useTranslation } from "react-i18next";

import EditModal from "../common/edit-modal";
import { PrimaryButton, TertiaryButton } from "../common/button";
import { CustomInput, CustomMultiSelect } from "../common/custom-heroui";
import { Heading } from "../common/heading";
import { BuildingIcon } from "../icons";
import LoadingIndicator from "../common/loading-indicator";

import { jobService } from "@/lib/services/job-service";

type BuildingEditModalProps = {
  open?: boolean;
  data?: BuildingExpandResponseType;
  onClose: () => void;
  onSubmit?: (data: BuildingUpdateRequestType & { jobIds?: string[] }) => void;
};

const defaultFormData: BuildingCreateRequestType & { jobIds: string[] } = {
  name: "",
  jobIds: [],
};

export default function BuildingEditModal({
  open,
  data,
  onClose,
  onSubmit,
}: BuildingEditModalProps) {
  const { t } = useTranslation("buildings");
  const { t: tCommon } = useTranslation("common");

  const [formData, setFormData] = useState(defaultFormData);
  const [allJobs, setAllJobs] = useState<JobResponseType[]>([]);
  const [loadingJobs, setLoadingJobs] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (open) {
      if (data) {
        setFormData({
          name: data.name || "",
          jobIds: (data.jobs?.map((p) => p.id) as string[]) || [],
        });
      } else {
        setFormData(defaultFormData);
      }
    }
  }, [open, data]);

  useEffect(() => {
    const fetchAllJobs = async () => {
      if (!open || allJobs.length > 0) return;

      setLoadingJobs(true);
      try {
        const jobData = await jobService.getJobs({
          page: 1,
          countPerPage: 1000,
        });

        // Fetch generation status for each job and filter
        const jobsWithStatus = await Promise.all(
          (jobData.items || []).map(async (job) => {
            try {
              const statusData = await jobService.getJobGenerationStatus(
                job.id,
              );

              return { ...job, generationStatus: statusData.status };
            } catch (error) {
              console.error(`Error fetching status for job ${job.id}:`, error);

              return { ...job, generationStatus: "not_generated" };
            }
          }),
        );

        // Filter: only show jobs that are not triggered (not_generated status)
        // This excludes jobs with "success", "running", and "fail" statuses
        const filteredJobs = jobsWithStatus.filter(
          (job: any) => job.generationStatus === "not_generated",
        );

        setAllJobs(filteredJobs);
      } catch (error) {
        console.error("Error loading all jobs:", error);
      } finally {
        setLoadingJobs(false);
      }
    };

    fetchAllJobs();
  }, [open, allJobs.length]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (onSubmit && !isSubmitting) {
      setIsSubmitting(true);
      try {
        await onSubmit(formData);
      } finally {
        setIsSubmitting(false);
      }
    }
  };

  const handleClose = () => {
    setFormData(defaultFormData);
    onClose();
  };

  const jobOptions = allJobs.map((job: JobResponseType) => ({
    key: job.id,
    label: job.name || `Job ${job.id.slice(0, 8)}`,
    value: job.id,
  }));

  return (
    <EditModal open={open} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={<BuildingIcon className="text-main-primary" />}
        title={data ? t("editBuilding") : t("createBuilding")}
      />
      {isSubmitting && (
        <div className="absolute inset-0 bg-white/80 flex items-center justify-center z-50 rounded-lg">
          <div className="flex flex-col items-center space-y-4">
            <LoadingIndicator size="lg" />
            <div className="text-gray-500 text-lg font-medium">
              {tCommon("loading")}...
            </div>
          </div>
        </div>
      )}
      <form onSubmit={handleSubmit}>
        <div className="space-y-4">
          <CustomInput
            required
            className="w-full"
            label={tCommon("name")}
            placeholder=""
            value={formData.name || ""}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          />
          <CustomMultiSelect
            className="w-full"
            label={tCommon("jobs")}
            options={jobOptions}
            placeholder={
              loadingJobs ? tCommon("loading") : tCommon("selectJobs")
            }
            value={formData.jobIds}
            onSelectionChange={(selectedIds) => {
              setFormData({ ...formData, jobIds: selectedIds });
            }}
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isSubmitting} type="submit">
            {data ? tCommon("edit") : t("createBuilding")}
          </PrimaryButton>
          <TertiaryButton
            disabled={isSubmitting}
            type="button"
            onClick={handleClose}
          >
            {tCommon("cancel")}
          </TertiaryButton>
        </div>
      </form>
    </EditModal>
  );
}

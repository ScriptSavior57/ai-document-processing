import type {
  JobCreateRequestType,
  JobDetailedResponseType,
  JobUpdateRequestType,
} from "@/types/job-types";

import { useState, useEffect } from "react";
import { Input } from "@heroui/input";
import { Button } from "@heroui/button";
import { useRouter } from "next/navigation";

interface JobFormProps {
  initialData?: JobDetailedResponseType;
  onCreate?: (data: JobCreateRequestType) => Promise<void>;
  onUpdate?: (data: JobUpdateRequestType) => Promise<void>;
  isLoading: boolean;
}

export default function JobForm({
  initialData,
  onCreate,
  onUpdate,
  isLoading,
}: JobFormProps) {
  const router = useRouter();
  // TODO: Year-built field is hidden from UI but hardcoded to 2025 in form data
  const [formData, setFormData] = useState<
    JobCreateRequestType | JobUpdateRequestType
  >({
    name: "",
    description: "",
    yearBuilt: 2025, // TODO: Hardcoded value, field removed from UI
    jvmClientCode: "",
    clientName: "",
    jobCode: "",
    pjcUserId: "",
  });

  const isEditMode = initialData?.id !== undefined;

  useEffect(() => {
    if (initialData) {
      // Extract PJC user ID from job data if available
      const pjcUserId =
        initialData.pjcUserIds && initialData.pjcUserIds.length > 0
          ? initialData.pjcUserIds[0]
          : "";

      // TODO: Year-built field is hidden from UI but maintained in form data
      setFormData({
        name: initialData.name || "",
        description: initialData.description || "",
        yearBuilt: initialData.yearBuilt || 2025, // TODO: Default to 2025 if not set
        jvmClientCode: initialData.jvmClientCode || "",
        clientName: initialData.clientName || "",
        jobCode: initialData.jobCode || "",
        pjcUserId: pjcUserId, // Now gets actual PJC user ID from job-user relationships
        summary: "",
      });
    }
  }, [initialData]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>,
  ) => {
    const { name, value } = e.target;

    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // TODO: Year-built is hardcoded to 2025, field removed from UI
    // Description is now optional in backend API
    const submitData = {
      ...formData,
      yearBuilt: 2025,
      description: formData.description || "", // Backend now handles empty string properly
    };

    if (isEditMode) {
      await onUpdate?.(submitData as JobUpdateRequestType);
    } else {
      await onCreate?.(submitData as JobCreateRequestType);
    }
  };

  // Determine button text based on the mode
  const buttonText = isEditMode ? "Update Job" : "Create Job";

  return (
    <form className="flex flex-col gap-6" onSubmit={handleSubmit}>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium" htmlFor="name">
            Job Name *
          </label>
          <Input
            isRequired
            id="name"
            name="name"
            placeholder="Enter job name"
            value={formData.name || ""}
            variant="bordered"
            onChange={handleChange}
          />
        </div>

        {/* TODO: Year-built field removed from UI, value hardcoded to 2025 in handleSubmit */}
        {/* <div className="flex flex-col gap-2">
          <label className="text-sm font-medium" htmlFor="yearBuilt">
            Year Built
          </label>
          <Input
            id="yearBuilt"
            max="2100"
            min="1800"
            name="yearBuilt"
            placeholder="Enter year built"
            type="number"
            value={formData.yearBuilt?.toString() || ""}
            variant="bordered"
            onChange={handleNumberChange}
          />
        </div> */}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium" htmlFor="jvmClientCode">
            JVM Client Code *
          </label>
          <Input
            isRequired
            id="jvmClientCode"
            name="jvmClientCode"
            placeholder="Enter JVM client code"
            value={formData.jvmClientCode || ""}
            variant="bordered"
            onChange={handleChange}
          />
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium" htmlFor="clientName">
            Client Name *
          </label>
          <Input
            isRequired
            id="clientName"
            name="clientName"
            placeholder="Enter client name"
            value={formData.clientName || ""}
            variant="bordered"
            onChange={handleChange}
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium" htmlFor="jobCode">
            Job Code (alphanumeric, starts with &apos;z&apos;) *
          </label>
          <Input
            isRequired
            id="jobCode"
            name="jobCode"
            placeholder="z12345"
            value={formData.jobCode || ""}
            variant="bordered"
            onChange={(e) => {
              const value = e.target.value;

              if (
                value === "" ||
                (value.startsWith("z") && /^z[a-zA-Z0-9]*$/.test(value))
              ) {
                handleChange(e);
              }
            }}
          />
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium" htmlFor="pjcUserId">
            PJC User ID *
          </label>
          <Input
            isRequired
            id="pjcUserId"
            name="pjcUserId"
            placeholder="Enter PJC User ID"
            value={formData.pjcUserId || ""}
            variant="bordered"
            onChange={handleChange}
          />
        </div>
      </div>

      {isEditMode && (
        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium" htmlFor="summary">
            Job Summary
          </label>
          <textarea
            className="w-full min-h-[120px] text-sm rounded-md border border-default-200 bg-transparent px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary"
            id="summary"
            name="summary"
            placeholder="Enter a job summary"
            rows={4}
            value={""}
            onChange={handleChange}
          />
        </div>
      )}

      <div className="flex flex-col gap-2">
        <label className="text-sm font-medium" htmlFor="description">
          Job Description
        </label>
        <textarea
          className="w-full min-h-[120px] text-sm rounded-md border border-default-200 bg-transparent px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary"
          id="description"
          name="description"
          placeholder="Enter a detailed job description"
          rows={4}
          value={formData.description || ""}
          onChange={handleChange}
        />
      </div>

      <div className="flex gap-4 justify-end mt-4">
        <Button
          disabled={isLoading}
          type="button"
          variant="flat"
          onClick={() => router.back()}
        >
          Cancel
        </Button>
        <Button color="primary" isLoading={isLoading} type="submit">
          {buttonText}
        </Button>
      </div>
    </form>
  );
}

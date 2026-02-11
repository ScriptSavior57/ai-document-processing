"use client";

import { useState, useEffect, FormEvent } from "react";
import { useRouter } from "next/navigation";
import { Input, Textarea } from "@heroui/input";
import { Button } from "@heroui/button";
import { Form } from "@heroui/react";

import { jobService } from "@/lib/services/job-service";
import { JobCreateRequestType, JobUpdateRequestType } from "@/types/job-types";

// TODO: Year-built field is hidden from UI but hardcoded to 2025 in form data
const defaultFormData = {
  name: "",
  yearBuilt: 2025, // TODO: Hardcoded value, field removed from UI
  description: "",
  jvmClientCode: "",
  clientName: "",
  jobCode: "",
  pjcUserId: "",
};

export default function JobEditForm(props: {
  onSubmit: (data: JobCreateRequestType | JobUpdateRequestType) => void;
  id?: string;
}) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] =
    useState<JobCreateRequestType>(defaultFormData);

  const handleCancel = () => {
    router.push("/");
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (props.onSubmit) {
      // TODO: Year-built is hardcoded to 2025, field removed from UI
      // Description is now optional in backend API
      props.onSubmit({
        ...formData,
        yearBuilt: 2025,
        description: formData.description || "", // Backend now handles empty string properly
      });
    }
  };

  useEffect(() => {
    if (props.id) {
      setLoading(true);
      jobService
        .getJob(props.id)
        .then((res) => {
          // Extract PJC user ID from job data if available
          const pjcUserId =
            res?.pjcUserIds && res.pjcUserIds.length > 0
              ? res.pjcUserIds[0]
              : "";

          // TODO: Year-built field is hidden from UI but maintained in form data
          setFormData({
            name: res?.name ? res?.name : "",
            yearBuilt: res?.yearBuilt ? res?.yearBuilt : 2025, // TODO: Default to 2025 if not set
            description: res?.description ? res?.description : "",
            jvmClientCode: res?.jvmClientCode ? res?.jvmClientCode : "",
            clientName: res?.clientName ? res?.clientName : "",
            jobCode: res?.jobCode ? res?.jobCode : "",
            pjcUserId: pjcUserId, // Now gets actual PJC user ID from job-user relationships
          });
        })
        .finally(() => setLoading(false));
    }
  }, []);

  return (
    <Form
      className="w-full flex gap-3 p-0 sm:p-4"
      onSubmit={handleSubmit}
      // validationErrors={errors}
    >
      <div className="w-full gap-3 flex flex-col sm:flex-row">
        <Input
          isRequired
          className="mb-3"
          label="Job Name"
          labelPlacement="outside"
          name="name"
          placeholder="Enter job name"
          value={formData.name}
          variant="bordered"
          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
        />

        {/* TODO: Year-built field removed from UI, value hardcoded to 2025 in handleSubmit */}
        {/* <Input
          className="mb-3"
          label="Year Built"
          labelPlacement="outside"
          max="2100"
          min="1800"
          name="yearBuilt"
          placeholder="Enter year built"
          type="number"
          value={formData.yearBuilt?.toString()}
          variant="bordered"
          onChange={(e) =>
            setFormData({ ...formData, yearBuilt: +e.target.value })
          }
        /> */}
      </div>

      <Input
        isRequired
        className="mb-3"
        label="JVM Client Code"
        labelPlacement="outside"
        name="jvmClientCode"
        placeholder="Enter JVM client code"
        value={formData.jvmClientCode}
        variant="bordered"
        onChange={(e) =>
          setFormData({ ...formData, jvmClientCode: e.target.value })
        }
      />

      <Input
        isRequired
        className="mb-3"
        label="Client Name"
        labelPlacement="outside"
        name="clientName"
        placeholder="Enter client name"
        value={formData.clientName}
        variant="bordered"
        onChange={(e) =>
          setFormData({ ...formData, clientName: e.target.value })
        }
      />

      <Input
        isRequired
        className="mb-3"
        label="Job Code (alphanumeric, starts with 'z')"
        labelPlacement="outside"
        name="jobCode"
        placeholder="z12345"
        value={formData.jobCode}
        variant="bordered"
        onChange={(e) => {
          const value = e.target.value;

          if (
            value === "" ||
            (value.startsWith("z") && /^z[a-zA-Z0-9]*$/.test(value))
          ) {
            setFormData({ ...formData, jobCode: value });
          }
        }}
      />

      <Input
        isRequired
        className="mb-3"
        label="PJC User ID"
        labelPlacement="outside"
        name="pjcUserId"
        placeholder="Enter PJC User ID"
        value={formData.pjcUserId}
        variant="bordered"
        onChange={(e) =>
          setFormData({ ...formData, pjcUserId: e.target.value })
        }
      />

      <Textarea
        label="Description"
        labelPlacement="outside"
        name="description"
        placeholder="Enter your description"
        value={formData.description || ""}
        variant="bordered"
        onChange={(e) =>
          setFormData({ ...formData, description: e.target.value })
        }
      />

      <div className="w-full flex justify-end gap-4 mt-4">
        <Button disabled={loading} onPress={handleCancel}>
          Cancel
        </Button>
        <Button color="primary" disabled={loading} type="submit">
          Save
        </Button>
      </div>
    </Form>
  );
}

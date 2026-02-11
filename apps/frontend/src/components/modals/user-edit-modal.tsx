"use client";

import type {
  UserUpdateRequestType,
  UserRole,
  UserResponseType,
} from "@/types/user-types";

import { useState, useEffect, FormEvent } from "react";
import { useTranslation } from "react-i18next";

import EditModal from "../common/edit-modal";
import { PrimaryButton, TertiaryButton } from "../common/button";
import { CustomInput } from "../common/custom-heroui";
import { Heading } from "../common/heading";
import { UserIcon } from "../icons";
import LoadingIndicator from "../common/loading-indicator";

type UserEditModalProps = {
  open?: boolean;
  data?: UserResponseType;
  onClose: () => void;
  onSubmit?: (data: UserUpdateRequestType) => void;
};

const defaultFormData: Omit<UserUpdateRequestType, "role"> & {
  role: UserRole;
} = {
  firstName: "",
  lastName: "",
  emailAddress: "",
  password: "",
  role: "EDITOR",
};

export default function UserEditModal({
  open,
  data,
  onClose,
  onSubmit,
}: UserEditModalProps) {
  const { t } = useTranslation("users");
  const { t: tCommon } = useTranslation("common");

  const [formData, setFormData] = useState(defaultFormData);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (open) {
      if (data) {
        setFormData({
          firstName: data.firstName || "",
          lastName: data.lastName || "",
          emailAddress: data.emailAddress || "",
          password: "",
          role: data.role || "EDITOR",
        });
      } else {
        setFormData(defaultFormData);
      }
    }
  }, [open, data]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (onSubmit && !isSubmitting) {
      setIsSubmitting(true);
      try {
        const { role, ...rest } = formData;
        const submitData: UserUpdateRequestType = {
          ...rest,
          role: role || "EDITOR",
        };

        if (!submitData.password) {
          delete submitData.password;
        }
        await onSubmit(submitData);
      } finally {
        setIsSubmitting(false);
      }
    }
  };

  const handleClose = () => {
    onClose();
  };

  return (
    <EditModal open={open} onClose={handleClose}>
      <Heading
        className="text-main-primary"
        icon={<UserIcon className="text-main-primary  fill-main-primary" />}
        title={data ? t("editUser") : t("createUser")}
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
            label={t("lastName")}
            placeholder=""
            value={formData.lastName || ""}
            onChange={(e) =>
              setFormData({ ...formData, lastName: e.target.value })
            }
          />
          <CustomInput
            required
            className="w-full"
            label={t("firstName")}
            placeholder=""
            value={formData.firstName || ""}
            onChange={(e) =>
              setFormData({ ...formData, firstName: e.target.value })
            }
          />
          <CustomInput
            required
            className="w-full"
            label={tCommon("email")}
            type="email"
            value={formData.emailAddress || ""}
            onChange={(e) =>
              setFormData({ ...formData, emailAddress: e.target.value })
            }
          />
          <CustomInput
            className="w-full"
            label={tCommon("password")}
            placeholder={data ? "Enter new password" : "••••••"}
            required={!data}
            type="password"
            value={formData.password || ""}
            onChange={(e) =>
              setFormData({ ...formData, password: e.target.value })
            }
          />
        </div>
        <div className="w-full flex justify-end gap-4 my-4">
          <PrimaryButton disabled={isSubmitting} type="submit">
            {data ? tCommon("edit") : t("createUser")}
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

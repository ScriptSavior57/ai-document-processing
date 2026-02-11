"use client";

import type {
  UserCreateRequestType,
  UserUpdateRequestType,
  UserRole,
} from "@/types/user-types";

import { useState } from "react";
import { Button } from "@heroui/button";
import { Input } from "@heroui/input";
import { Select, SelectItem } from "@heroui/select";
import { useTranslation } from "react-i18next";

import { UserResponseType } from "@/types/user-types";

interface UserFormProps {
  initialData?: UserResponseType;
  onSubmit: (
    data: UserCreateRequestType | UserUpdateRequestType,
  ) => Promise<void>;
  isLoading: boolean;
}

export default function UserForm({
  initialData,
  onSubmit,
  isLoading,
}: UserFormProps) {
  const [firstName, setFirstName] = useState(initialData?.firstName || "");
  const [lastName, setLastName] = useState(initialData?.lastName || "");
  const [emailAddress, setEmailAddress] = useState(
    initialData?.emailAddress || "",
  );
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<UserRole>(initialData?.role || "EDITOR");
  const { t } = useTranslation("users");

  const isEditMode = !!initialData;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      // In edit mode, only include fields that have changed
      if (isEditMode) {
        const updatedData: UserUpdateRequestType = {};

        if (firstName !== initialData.firstName)
          updatedData.firstName = firstName;
        if (lastName !== initialData.lastName) updatedData.lastName = lastName;
        if (emailAddress !== initialData.emailAddress)
          updatedData.emailAddress = emailAddress;
        if (password) updatedData.password = password;
        if (role !== initialData.role) updatedData.role = role;

        await onSubmit(updatedData);
      } else {
        // In create mode, include all required fields
        await onSubmit({
          firstName,
          lastName,
          emailAddress,
          password,
          role,
        } as UserCreateRequestType);
      }
    } catch (error) {
      // eslint-disable-next-line no-console
      console.error("Form submission error:", error);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        <div>
          <label className="block text-sm font-medium mb-1" htmlFor="firstName">
            {t("firstName")}
          </label>
          <Input
            required
            id="firstName"
            placeholder={t("enterName")}
            value={firstName}
            onChange={(e) => setFirstName(e.target.value)}
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1" htmlFor="lastName">
            {t("lastName")}
          </label>
          <Input
            required
            id="lastName"
            placeholder={t("enterName")}
            value={lastName}
            onChange={(e) => setLastName(e.target.value)}
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1" htmlFor="email">
            {t("email")}
          </label>
          <Input
            required
            id="email"
            placeholder={t("enterEmail")}
            type="email"
            value={emailAddress}
            onChange={(e) => setEmailAddress(e.target.value)}
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1" htmlFor="password">
            {t("password")}
          </label>
          <Input
            id="password"
            placeholder={t("enterPassword")}
            required={!isEditMode}
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1" htmlFor="role">
            {t("role")}
          </label>
          <Select
            className="w-full"
            id="role"
            placeholder={t("selectRole")}
            selectedKeys={[role]}
            onChange={(e) => setRole(e.target.value as UserRole)}
          >
            <SelectItem key="ADMINISTRATOR">{t("admin")}</SelectItem>
            <SelectItem key="MANAGER">{t("manager")}</SelectItem>
            <SelectItem key="EDITOR">{t("user")}</SelectItem>
          </Select>
        </div>
      </div>

      <div className="flex justify-end space-x-3">
        <Button
          color="primary"
          isDisabled={isLoading}
          isLoading={isLoading}
          type="submit"
        >
          {isEditMode ? t("updateUser") : t("createUser")}
        </Button>
      </div>
    </form>
  );
}

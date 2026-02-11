import React, { useState } from "react";
import {
  Modal,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalFooter,
} from "@heroui/react";
import { useTranslation } from "react-i18next";

import { TertiaryButton } from "./tertiary-button";

import { useAuth } from "@/app/auth-context";
import { WarningFillIcon } from "@/components/icons";

type DangerDeleteButtonProps = {
  children: React.ReactNode;
  onClick?: () => void;
  className?: string;
  icon?: React.ReactNode;
} & React.ButtonHTMLAttributes<HTMLButtonElement>;

export const DangerDeleteButton = ({
  children,
  onClick,
  className = "",
  icon,
  ...props
}: DangerDeleteButtonProps) => {
  const { isEditor } = useAuth();
  const { t } = useTranslation("common");
  const [showAccessDeniedModal, setShowAccessDeniedModal] = useState(false);

  const handleClick = () => {
    if (isEditor()) {
      setShowAccessDeniedModal(true);
    } else {
      onClick?.();
    }
  };

  const handleCloseModal = () => {
    setShowAccessDeniedModal(false);
  };

  return (
    <>
      <button
        className={`
          flex items-center justify-center
          h-[52px]
          px-[17px]
          bg-danger
          border-2 border-danger
          text-text-white
          rounded-lg
          text-button-m-bold
          gap-2.5
          hover:bg-background-white hover:border-danger hover:text-danger
          transition-all duration-200
          ${className}
        `}
        onClick={handleClick}
        {...props}
      >
        {icon && (
          <span className="flex items-center justify-center">{icon}</span>
        )}
        <span>{children}</span>
      </button>

      <Modal
        isOpen={showAccessDeniedModal}
        placement="center"
        size="md"
        onClose={handleCloseModal}
      >
        <ModalContent>
          {(_onClose) => (
            <>
              <ModalHeader className="flex items-center justify-start gap-1 text-[#FF3B30]">
                <WarningFillIcon size={36} />
                {t("accessDenied")}
              </ModalHeader>
              <ModalBody>
                <p className="text-sm md:text-base">{t("permissionDenied")}</p>
              </ModalBody>
              <ModalFooter>
                <div className="flex flex-row gap-2 w-full justify-end">
                  <TertiaryButton onClick={handleCloseModal}>
                    {t("ok")}
                  </TertiaryButton>
                </div>
              </ModalFooter>
            </>
          )}
        </ModalContent>
      </Modal>
    </>
  );
};

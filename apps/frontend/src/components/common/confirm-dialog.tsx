import React from "react";
import { Modal, ModalContent, ModalHeader, ModalBody } from "@heroui/react";

import { CheckCircleIcon } from "@/components/icons";
import { PrimaryButton } from "@/components/common/button";

interface ConfirmDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm?: () => void;
  title: string;
  message: string;
  confirmText?: string;
  type?: "success" | "info" | "warning" | "error";
}

export const ConfirmDialog: React.FC<ConfirmDialogProps> = ({
  isOpen,
  onClose,
  onConfirm,
  title,
  message,
  confirmText = "OK",
  type = "success",
}) => {
  const handleConfirm = () => {
    onConfirm?.();
    onClose();
  };

  const getIconAndColor = () => {
    switch (type) {
      case "success":
        return {
          icon: <CheckCircleIcon className="text-green-600" size={36} />,
          titleColor: "text-green-600",
        };
      case "info":
        return {
          icon: <CheckCircleIcon className="text-blue-600" size={36} />,
          titleColor: "text-blue-600",
        };
      case "warning":
        return {
          icon: <CheckCircleIcon className="text-yellow-600" size={36} />,
          titleColor: "text-yellow-600",
        };
      case "error":
        return {
          icon: <CheckCircleIcon className="text-red-600" size={36} />,
          titleColor: "text-red-600",
        };
      default:
        return {
          icon: <CheckCircleIcon className="text-green-600" size={36} />,
          titleColor: "text-green-600",
        };
    }
  };

  const { icon, titleColor } = getIconAndColor();

  return (
    <Modal isOpen={isOpen} placement="center" size="md" onClose={onClose}>
      <ModalContent>
        <ModalHeader className="flex items-center justify-start gap-3">
          {icon}
          <span className={`text-lg font-semibold ${titleColor}`}>{title}</span>
        </ModalHeader>
        <ModalBody>
          <div className="pb-4">
            <p className="text-sm md:text-base text-text-black mb-6">
              {message}
            </p>
            <div className="flex justify-end">
              <PrimaryButton onClick={handleConfirm}>
                {confirmText}
              </PrimaryButton>
            </div>
          </div>
        </ModalBody>
      </ModalContent>
    </Modal>
  );
};

export default ConfirmDialog;

"use client";

import {
  Modal,
  ModalBody,
  ModalContent,
  ModalHeader,
  useDisclosure,
} from "@heroui/react";

type EditModalProps = {
  title?: string;
  open?: boolean;
  onClose?: () => void;
  children?: React.ReactNode;
};

export default function EditModal(props: EditModalProps) {
  const { onOpenChange } = useDisclosure();

  return (
    <Modal
      isOpen={props.open}
      radius="lg"
      size="xl"
      onClose={props.onClose}
      onOpenChange={onOpenChange}
    >
      <ModalContent>
        <ModalHeader className="flex flex-col gap-1 text-center">
          {props.title}
        </ModalHeader>
        <ModalBody>{props.children}</ModalBody>
      </ModalContent>
    </Modal>
  );
}

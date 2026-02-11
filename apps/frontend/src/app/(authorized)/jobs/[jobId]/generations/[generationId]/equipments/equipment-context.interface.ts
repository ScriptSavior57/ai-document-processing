import type { EquipmentResponseType } from "@/types/equipment-types";

export interface EquipmentContextType {
  equipments: EquipmentResponseType[];
  loadingEquipments: boolean;
  page: number;
  setPage: (page: number) => void;
  countPerPage: number;
  setCountPerPage: (countPerPage: number) => void;
  totalPages: number;
  totalCount: number;
  search: string;
  setSearch: (search: string) => void;
  fetchEquipments: (jobId: string) => Promise<void>;
  currentJobId: string | null;
  setCurrentJobId: (jobId: string | null) => void;
  getEquipmentById: (equipmentId: string) => EquipmentResponseType | undefined;
  hasFetched: boolean;
}

import api from "./_api";

export const equipmentRoomApi = {
  getEquipmentRoom: async (params: {
    equipmentId?: string;
    roomId?: string;
    page?: number;
    countPerPage?: number;
    expand?: boolean;
    fetchAll?: boolean;
  }) => {
    const response = await api.get("/equipment-room", {
      params: {
        equipmentId: params?.equipmentId,
        roomId: params?.roomId,
        page: params?.page || 1,
        countPerPage: params?.countPerPage || 10,
        expand: true,
        fetchAll: params?.fetchAll,
      },
    });

    return response.data;
  },
};

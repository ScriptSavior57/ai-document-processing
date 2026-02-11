import api from "./_api";

export const floorRoomApi = {
  getFloorRoom: async (params: {
    floorId?: string;
    roomId?: string;
    page?: number;
    countPerPage?: number;
    fetchAll?: boolean;
  }) => {
    const response = await api.get("/floor-room", {
      params: {
        floorId: params?.floorId,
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

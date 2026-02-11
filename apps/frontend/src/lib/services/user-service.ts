import type {
  UserCreateRequestType,
  UserPaginatedResponseType,
  UserResponseType,
  UserUpdateRequestType,
} from "@/types/user-types";

import { AxiosInstance } from "axios";

import api from "./_api";

class UserService {
  constructor(private readonly api: AxiosInstance) {}

  async getUsers(
    page: number,
    countPerPage: number,
    search?: string,
    sortBy?: string,
    roles?: string[],
  ) {
    const searchParams = new URLSearchParams();

    if (search) {
      searchParams.append("search", search);
    }
    if (sortBy) {
      searchParams.append("sortBy", sortBy);
    }
    if (roles && roles.length > 0) {
      roles.forEach((role) => {
        searchParams.append("roles", role);
      });
    }
    searchParams.append("page", page.toString());
    searchParams.append("countPerPage", countPerPage.toString());
    searchParams.append("expand", "true"); // Add expand=true to get job details

    return new Promise<UserPaginatedResponseType>(async (resolve, reject) => {
      this.api
        .get<UserPaginatedResponseType>(`/users?${searchParams.toString()}`)
        .then((response) => {
          resolve(response.data);
        })
        .catch((error) => {
          reject(error);
        });
    });
  }

  async getUsersByRoles(
    page: number,
    countPerPage: number,
    roles: string[],
    search?: string,
    sortBy?: string,
  ) {
    return this.getUsers(page, countPerPage, search, sortBy, roles);
  }

  async createUser(user: UserCreateRequestType) {
    return new Promise<UserResponseType>(async (resolve, reject) => {
      this.api
        .post<UserResponseType>("/users", user)
        .then((response) => {
          resolve(response.data);
        })
        .catch((error) => {
          reject(error);
        });
    });
  }

  async getUser(id: string) {
    return new Promise<UserResponseType>(async (resolve, reject) => {
      this.api
        .get<UserResponseType>(`/users/${id}`)
        .then((response) => {
          resolve(response.data);
        })
        .catch((error) => {
          reject(error);
        });
    });
  }

  async updateUser(id: string, user: UserUpdateRequestType) {
    return new Promise<UserResponseType>(async (resolve, reject) => {
      this.api
        .patch<UserResponseType>(`/users/${id}`, user)
        .then((response) => {
          resolve(response.data);
        })
        .catch((error) => {
          reject(error);
        });
    });
  }

  async deleteUser(id: string) {
    return new Promise<void>(async (resolve, reject) => {
      this.api
        .post(`/users/${id}/soft-delete`)
        .then(() => {
          resolve();
        })
        .catch((error) => {
          reject(error);
        });
    });
  }
}

export const userService = new UserService(api);

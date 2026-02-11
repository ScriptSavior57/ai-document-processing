import { AxiosInstance } from "axios";

import api from "./_api";

import { LoginRequest, User, UserResponse } from "@/types/auth-types";

class AuthService {
  constructor(private readonly api: AxiosInstance) {}

  async login(credentials: LoginRequest) {
    return new Promise<UserResponse>(async (resolve, reject) => {
      try {
        const response = await this.api.post("/login", credentials);

        if (response.data) {
          const userData = response.data;

          if (!userData.user.id) {
            reject(new Error("Invalid user data received from server"));

            return;
          }

          resolve(userData);
        } else {
          reject(new Error("Unexpected response format from server"));
        }
      } catch (error) {
        reject(error);
      }
    });
  }

  async logout() {
    return new Promise<void>(async (resolve, reject) => {
      try {
        await this.api.get("/logout");
        resolve();
      } catch (error) {
        reject(error);
      }
    });
  }

  async me() {
    return new Promise<User>(async (resolve, reject) => {
      try {
        const response = await this.api.get("/me");

        if (response.data) {
          const userData = response.data;

          if (!userData.id) {
            reject(new Error("Invalid user data received from server"));

            return;
          }

          resolve(userData);
        } else {
          reject(new Error("No user data received"));
        }
      } catch (error: any) {
        if (
          error.response?.data?.error?.message?.includes(
            "has no attribute 'email'",
          )
        ) {
          this.logout().then(() => {
            reject(new Error("Session invalid. Please log in again."));
          });
        } else if (error.response?.status === 403) {
          reject(
            new Error(
              "You don't have permission to access this resource. Please check your role.",
            ),
          );
        } else {
          reject(error);
        }
      }
    });
  }
}

export const authService = new AuthService(api);

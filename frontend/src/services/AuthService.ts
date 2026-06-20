import { BaseService } from "../services/BaseService";
import type { User } from "../models/User";
import type { AuthResponse, RegisterPayload } from "@/types/api";

interface LoginApiResponse {
  access_token: string;
  token_type: string;
  user: {
    student_id: string;
    stu_name: string;
    stu_email: string;
    created_at: string;
    is_active: boolean;
  };
}

export class AuthService extends BaseService<User> {
  constructor(baseUrl: string) {
    super(baseUrl);
  }

  async login(email: string, password: string): Promise<AuthResponse> {
    try {
      const { data } = await this.httpClient.post<LoginApiResponse>("/auth/login", {
        email,
        password,
      });
      this.setAuthHeader(data.access_token);
      return {
        accessToken: data.access_token,
        tokenType: data.token_type,
        user: {
          id: data.user.student_id,
          name: data.user.stu_name,
          email: data.user.stu_email,
          createdAt: data.user.created_at,
        },
      };
    } catch (error) {
      return this.handleError(error);
    }
  }

  async register(payload: RegisterPayload): Promise<User> {
    try {
      const { data } = await this.httpClient.post("/auth/register", payload);
      return {
        id: data.student_id,
        name: data.stu_name,
        email: data.stu_email,
        createdAt: new Date(data.created_at),
        role: "student",
      };
    } catch (error) {
      return this.handleError(error);
    }
  }

  logout(): void {
    this.setAuthHeader(null);
    localStorage.removeItem("studypilot_token");
  }

  async refreshToken(): Promise<string> {
    // StudyPilot's backend issues long-lived tokens; this is a placeholder
    // for a future refresh-token endpoint.
    const token = localStorage.getItem("studypilot_token");
    if (!token) {
      throw new Error("No token available to refresh.");
    }
    return token;
  }
}

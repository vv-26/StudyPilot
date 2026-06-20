export type UserRole = "student" | "admin";

export interface User {
  id: string;
  email: string;
  name: string;
  createdAt: Date;
  role: UserRole;
}

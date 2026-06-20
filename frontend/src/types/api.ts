import type { QuestionType } from "../models/Question";

export interface RegisterPayload {
  name: string;
  email: string;
  password: string;
}

export interface AuthResponse {
  accessToken: string;
  tokenType: string;
  user: {
    id: string;
    name: string;
    email: string;
    createdAt: string;
  };
}

export interface QuestionFilter {
  topicId?: string;
  subjectName?: string;
  year?: number;
  keyword?: string;
  questionType?: QuestionType;
}

export interface PlanRequest {
  examDate: string; // ISO date
  dailyHours: number;
  subjects: string[]; // subject names, e.g. "Operating Systems"
  planName?: string;
}

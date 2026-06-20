import { BaseService } from "../services/BaseService";
import type { StudyPlan, TaskState } from "../models/StudyPlan";
import type { PlanRequest } from "../types/api";

interface TaskApiResponse {
  task_id: string;
  plan_id: string;
  task: string;
  estimated_time: number;
  due_date: string;
  state: string;
}

interface PlanApiResponse {
  plan_id: string;
  student_id: string;
  plan_name: string;
  status: string;
  created_at: string;
  tasks: TaskApiResponse[];
  completion_pct: number;
}

function mapPlan(p: PlanApiResponse): StudyPlan {
  return {
    id: p.plan_id,
    planName: p.plan_name,
    status: p.status,
    dailyEntries: p.tasks.map((t) => ({
      taskId: t.task_id,
      task: t.task,
      estimatedTime: t.estimated_time,
      dueDate: new Date(t.due_date),
      state: t.state as TaskState,
    })),
    generatedAt: new Date(p.created_at),
    completionPct: p.completion_pct,
  };
}

export class StudyPlanService extends BaseService<StudyPlan> {
  constructor(baseUrl: string) {
    super(baseUrl);
  }

  async generatePlan(payload: PlanRequest): Promise<StudyPlan> {
    try {
      const { data } = await this.httpClient.post<PlanApiResponse>("/plan/generate", {
        exam_date: payload.examDate,
        daily_hours: payload.dailyHours,
        subjects: payload.subjects,
        plan_name: payload.planName,
      });
      return mapPlan(data);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getPlan(planId: string): Promise<StudyPlan> {
    try {
      const { data } = await this.httpClient.get<PlanApiResponse>(`/plan/${planId}`);
      return mapPlan(data);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async markTopicComplete(planId: string, topicId: string): Promise<void> {
    try {
      await this.httpClient.patch(`/plan/${planId}/complete`, { topic_id: topicId });
    } catch (error) {
      return this.handleError(error);
    }
  }

  async exportPlanAsPDF(_planId: string): Promise<Blob> {
    // Placeholder: backend export endpoint not part of the current API;
    // reserved for a future FR-SPE-10 implementation.
    throw new Error("PDF export is not yet available.");
  }
}

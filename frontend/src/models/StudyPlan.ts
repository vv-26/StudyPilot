export type TaskState = "pending" | "in_progress" | "done";

export interface DayEntry {
  taskId: string;
  task: string;
  estimatedTime: number;
  dueDate: Date;
  state: TaskState;
}

export interface StudyPlan {
  id: string;
  planName: string;
  status: string;
  examDate?: Date;
  dailyEntries: DayEntry[];
  generatedAt: Date;
  completionPct: number;
}

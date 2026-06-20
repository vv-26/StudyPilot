import { create } from "zustand";
import { StudyPlanService } from "../services/StudyPlanService";
import { API_BASE_URL } from "../services";
import type { StudyPlan } from "../models/StudyPlan";
import type { PlanRequest } from "../types/api";
import { createBaseSlice, type BaseStore } from "../stores/BaseStore";

interface StudyPlanState {
  activePlan: StudyPlan | null;
  isGenerating: boolean;
}

interface StudyPlanActions {
  generate: (req: PlanRequest) => Promise<void>;
  markComplete: (topicId: string) => Promise<void>;
  getCompletionPercent: () => number;
  exportPDF: () => Promise<void>;
}

type StudyPlanStoreType = BaseStore<StudyPlanState & StudyPlanActions>;

const studyPlanService = new StudyPlanService(API_BASE_URL);

export const useStudyPlanStore = create<StudyPlanStoreType>((set, get) => ({
  ...createBaseSlice(set),
  activePlan: null,
  isGenerating: false,

  generate: async (req: PlanRequest) => {
    set({ isGenerating: true });
    get().setError(null);
    try {
      const plan = await studyPlanService.generatePlan(req);
      set({ activePlan: plan });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to generate study plan.");
      throw err;
    } finally {
      set({ isGenerating: false });
    }
  },

  markComplete: async (topicId: string) => {
    const plan = get().activePlan;
    if (!plan) return;
    try {
      await studyPlanService.markTopicComplete(plan.id, topicId);
      const refreshed = await studyPlanService.getPlan(plan.id);
      set({ activePlan: refreshed });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to update progress.");
    }
  },

  getCompletionPercent: () => get().activePlan?.completionPct ?? 0,

  exportPDF: async () => {
    const plan = get().activePlan;
    if (!plan) return;
    try {
      await studyPlanService.exportPlanAsPDF(plan.id);
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Export is not available yet.");
    }
  },
}));

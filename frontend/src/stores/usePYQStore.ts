import { create } from "zustand";
import { PYQService } from "../services/PYQService";
import { API_BASE_URL } from "../services";
import type { Question } from "../models/Question";
import type { Topic } from "../models/Topic";
import type { QuestionFilter } from "../types/api";
import { createBaseSlice, type BaseStore } from "../stores/BaseStore";

interface PYQState {
  questions: Question[];
  topics: Topic[];
  activeFilters: QuestionFilter;
}

interface PYQActions {
  uploadSyllabus: (file: File, subjectName: string) => Promise<void>;
  uploadPYQ: (file: File, year: number, subjectName: string) => Promise<void>;
  fetchQuestions: () => Promise<void>;
  fetchWeightage: (subjectName: string) => Promise<void>;
  applyFilter: (filter: Partial<QuestionFilter>) => void;
  getTopicsSorted: () => Topic[];
}

type PYQStoreType = BaseStore<PYQState & PYQActions>;

const pyqService = new PYQService(API_BASE_URL);

export const usePYQStore = create<PYQStoreType>((set, get) => ({
  ...createBaseSlice(set),
  questions: [],
  topics: [],
  activeFilters: {},

  uploadSyllabus: async (file: File, subjectName: string) => {
    get().setLoading(true);
    get().setError(null);
    try {
      const topics = await pyqService.uploadSyllabus(file, subjectName);
      set({ topics });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to upload syllabus.");
      throw err;
    } finally {
      get().setLoading(false);
    }
  },

  uploadPYQ: async (file: File, year: number, subjectName: string) => {
    get().setLoading(true);
    get().setError(null);
    try {
      await pyqService.uploadPYQ(file, year, subjectName);
      await get().fetchQuestions();
      await get().fetchWeightage(subjectName);
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to upload PYQ.");
      throw err;
    } finally {
      get().setLoading(false);
    }
  },

  fetchQuestions: async () => {
    get().setLoading(true);
    get().setError(null);
    try {
      const questions = await pyqService.getQuestionBank(get().activeFilters);
      set({ questions });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to load question bank.");
    } finally {
      get().setLoading(false);
    }
  },

  fetchWeightage: async (subjectName: string) => {
    get().setLoading(true);
    get().setError(null);
    try {
      const topics = await pyqService.getWeightageData(subjectName);
      set({ topics });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to load weightage data.");
    } finally {
      get().setLoading(false);
    }
  },

  applyFilter: (filter: Partial<QuestionFilter>) => {
    set((state) => ({ activeFilters: { ...state.activeFilters, ...filter } }));
    void get().fetchQuestions();
  },

  getTopicsSorted: () => [...get().topics].sort((a, b) => b.weightage - a.weightage),
}));

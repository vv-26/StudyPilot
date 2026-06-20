import { create } from "zustand";
import { DocumentService } from "../services/DocumentService";
import { API_BASE_URL } from "../services";
import type { Document, ProcessingStatus } from "../models/Document";
import { createBaseSlice, type BaseStore } from "../stores/BaseStore";

interface DocumentState {
  documents: Document[];
  isUploading: boolean;
  uploadProgress: number;
  selectedDocId: string | null;
}

interface DocumentActions {
  upload: (file: File, subject: string) => Promise<void>;
  fetchAll: () => Promise<void>;
  remove: (id: string) => Promise<void>;
  selectDocument: (id: string) => void;
  getByStatus: (status: ProcessingStatus) => Document[];
}

type DocumentStoreType = BaseStore<DocumentState & DocumentActions>;

const documentService = new DocumentService(API_BASE_URL);

export const useDocumentStore = create<DocumentStoreType>((set, get) => ({
  ...createBaseSlice(set),
  documents: [],
  isUploading: false,
  uploadProgress: 0,
  selectedDocId: null,

  upload: async (file: File, subject: string) => {
    set({ isUploading: true, uploadProgress: 0 });
    get().setError(null);
    try {
      const doc = await documentService.uploadDocument(file, subject);
      set((state) => ({ documents: [doc, ...state.documents] }));
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Upload failed.");
      throw err;
    } finally {
      set({ isUploading: false, uploadProgress: 100 });
    }
  },

  fetchAll: async () => {
    get().setLoading(true);
    get().setError(null);
    try {
      const documents = await documentService.getDocuments();
      set({ documents });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to load documents.");
    } finally {
      get().setLoading(false);
    }
  },

  remove: async (id: string) => {
    try {
      await documentService.deleteDocument(id);
      set((state) => ({ documents: state.documents.filter((d) => d.id !== id) }));
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to delete document.");
      throw err;
    }
  },

  selectDocument: (id: string) => set({ selectedDocId: id }),

  getByStatus: (status: ProcessingStatus) => get().documents.filter((d) => d.status === status),
}));

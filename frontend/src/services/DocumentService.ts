import { BaseService } from "../services/BaseService";
import type { Document, ProcessingStatus, FileType } from "../models/Document";

interface DocumentApiResponse {
  document_id: string;
  subject_id: string | null;
  name: string;
  file_type: string;
  status: string;
  size_bytes: number;
  chunk_count: number;
  uploaded_at: string;
}

function mapDocument(d: DocumentApiResponse): Document {
  return {
    id: d.document_id,
    name: d.name,
    subject: d.subject_id ?? "",
    fileType: d.file_type as FileType,
    status: d.status as ProcessingStatus,
    uploadedAt: new Date(d.uploaded_at),
    sizeBytes: d.size_bytes,
    chunkCount: d.chunk_count,
  };
}

export class DocumentService extends BaseService<Document> {
  constructor(baseUrl: string) {
    super(baseUrl);
  }

  async uploadDocument(file: File, subjectName: string): Promise<Document> {
    try {
      const formData = new FormData();
      formData.append("file", file);

      const { data } = await this.httpClient.post<DocumentApiResponse>(
        "/documents/upload",
        formData,
        {
          params: subjectName ? { subject_name: subjectName } : undefined,
          headers: { "Content-Type": "multipart/form-data" },
        }
      );
      return mapDocument(data);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getDocuments(): Promise<Document[]> {
    try {
      const { data } = await this.httpClient.get<DocumentApiResponse[]>("/documents");
      return data.map(mapDocument);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getDocumentById(id: string): Promise<Document> {
    try {
      const docs = await this.getDocuments();
      const found = docs.find((d) => d.id === id);
      if (!found) throw new Error("Document not found.");
      return found;
    } catch (error) {
      return this.handleError(error);
    }
  }

  async deleteDocument(id: string): Promise<void> {
    try {
      await this.httpClient.delete(`/documents/${id}`);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getProcessingStatus(id: string): Promise<ProcessingStatus> {
    try {
      const { data } = await this.httpClient.get<{ status: string }>(
        `/documents/${id}/status`
      );
      return data.status as ProcessingStatus;
    } catch (error) {
      return this.handleError(error);
    }
  }
}

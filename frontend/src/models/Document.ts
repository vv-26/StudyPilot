export type FileType = "pdf" | "ppt" | "pptx" | "png" | "jpg" | "jpeg";

export type ProcessingStatus = "uploaded" | "processing" | "ready" | "failed";

export interface Document {
  id: string;
  name: string;
  subject: string;
  fileType: FileType;
  status: ProcessingStatus;
  uploadedAt: Date;
  sizeBytes: number;
  chunkCount?: number;
}

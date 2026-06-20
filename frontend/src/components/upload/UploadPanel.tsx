import { useState, type DragEvent, type ChangeEvent } from "react";
import { UploadCloud, FileText, CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { BasePanel } from "../../components/common/BasePanel";
import { EmptyState } from "../../components/common/Feedback";
import { useDocumentStore } from "../../stores/useDocumentStore";

const ALLOWED_EXTENSIONS = ["pdf", "ppt", "pptx", "png", "jpg", "jpeg"];
const MAX_SIZE_MB = 50;

const STATUS_ICON: Record<string, JSX.Element> = {
  ready: <CheckCircle2 size={16} className="text-emerald-500" />,
  processing: <Loader2 size={16} className="animate-spin text-amber-500" />,
  uploaded: <Loader2 size={16} className="animate-spin text-amber-500" />,
  failed: <XCircle size={16} className="text-red-500" />,
};

export function UploadPanel() {
  const { documents, isUploading, error, upload, fetchAll, isLoading } = useDocumentStore();
  const [dragActive, setDragActive] = useState(false);
  const [selectedSubject, setSelectedSubject] = useState("");

  useState(() => {
    void fetchAll();
    return null;
  });

  function validateFile(file: File): boolean {
    const ext = file.name.split(".").pop()?.toLowerCase() ?? "";
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      return false;
    }
    const sizeMb = file.size / (1024 * 1024);
    return sizeMb <= MAX_SIZE_MB;
  }

  async function handleFiles(files: FileList | null) {
    if (!files || files.length === 0) return;
    for (const file of Array.from(files)) {
      if (!validateFile(file)) continue;
      await upload(file, selectedSubject);
    }
  }

  function handleDrop(e: DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setDragActive(false);
    void handleFiles(e.dataTransfer.files);
  }

  function handleFileSelect(e: ChangeEvent<HTMLInputElement>) {
    void handleFiles(e.target.files);
  }

  return (
    <BasePanel
      title="Study materials"
      description="Upload notes, slides, or textbooks. StudyPilot builds a searchable knowledge base from them."
      isLoading={isUploading || isLoading}
      error={error}
    >
      <div className="mb-4">
        <label className="mb-1.5 block text-sm font-medium text-slate-700">Subject</label>
        <input
          value={selectedSubject}
          onChange={(e) => setSelectedSubject(e.target.value)}
          placeholder="e.g. Operating Systems"
          className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
        />
      </div>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={handleDrop}
        className={`flex flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-10 text-center transition-colors ${
          dragActive ? "border-brand-400 bg-brand-50" : "border-slate-300 bg-slate-50"
        }`}
      >
        <UploadCloud size={32} className="mb-3 text-brand-500" />
        <p className="text-sm font-medium text-slate-700">Drag & drop files here</p>
        <p className="mt-1 text-xs text-slate-500">PDF, PPT, PPTX, PNG, JPG up to {MAX_SIZE_MB}MB</p>
        <label className="mt-4 cursor-pointer rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-brand-700">
          Browse files
          <input
            type="file"
            multiple
            accept=".pdf,.ppt,.pptx,.png,.jpg,.jpeg"
            className="hidden"
            onChange={handleFileSelect}
          />
        </label>
      </div>

      <div className="mt-5">
        <h3 className="mb-2 text-sm font-semibold text-slate-700">Uploaded resources</h3>
        {documents.length === 0 ? (
          <EmptyState
            title="No resources yet"
            description="Upload your first document to start building your knowledge base."
            icon={<FileText size={28} />}
          />
        ) : (
          <ul className="space-y-2">
            {documents.map((doc) => (
              <li
                key={doc.id}
                className="flex items-center justify-between rounded-xl border border-slate-200 bg-white px-3 py-2.5"
              >
                <div className="flex items-center gap-2.5 overflow-hidden">
                  <FileText size={16} className="shrink-0 text-slate-400" />
                  <div className="overflow-hidden">
                    <p className="truncate text-sm font-medium text-slate-800">{doc.name}</p>
                    <p className="text-xs text-slate-500">
                      {doc.fileType.toUpperCase()} · {(doc.sizeBytes / 1024).toFixed(0)} KB
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  {STATUS_ICON[doc.status]}
                  <span className="text-xs capitalize text-slate-500">{doc.status}</span>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </BasePanel>
  );
}

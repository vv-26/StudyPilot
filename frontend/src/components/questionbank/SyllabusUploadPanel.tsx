import { useState, type ChangeEvent } from "react";
import { BookOpen, CheckCircle2 } from "lucide-react";
import { usePYQStore } from "../../stores/usePYQStore";

/**
 * Lets the student upload a syllabus document (PDF or TXT) for a subject.
 * The backend extracts the topic/sub-topic outline via the LLM and stores
 * it, so PYQ classification and study planning use real, subject-specific
 * topics instead of a hardcoded list.
 */
export function SyllabusUploadPanel({ subjectName }: { subjectName: string }) {
  const { uploadSyllabus, isLoading, error, topics } = usePYQStore();
  const [uploaded, setUploaded] = useState(false);

  async function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file || !subjectName) return;
    setUploaded(false);
    await uploadSyllabus(file, subjectName);
    setUploaded(true);
    e.target.value = "";
  }

  return (
    <div className="mb-4 rounded-xl border border-slate-200 bg-white p-3">
      <div className="flex flex-wrap items-end gap-2">
        <div className="flex items-center gap-2">
          <BookOpen size={16} className="text-brand-500" />
          <span className="text-sm font-medium text-slate-700">Step 1: Upload syllabus</span>
        </div>
        <label
          className={`flex cursor-pointer items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
            subjectName ? "bg-brand-600 text-white hover:bg-brand-700" : "cursor-not-allowed bg-slate-200 text-slate-400"
          }`}
        >
          {isLoading ? "Reading syllabus…" : "Upload syllabus (PDF/TXT)"}
          <input
            type="file"
            accept=".pdf,.txt"
            disabled={!subjectName || isLoading}
            onChange={handleFileChange}
            className="hidden"
          />
        </label>
        {error && <span className="text-xs text-red-600">{error}</span>}
      </div>

      {uploaded && topics.length > 0 && (
        <div className="mt-3 rounded-lg bg-emerald-50 px-3 py-2 text-xs text-emerald-700">
          <div className="mb-1 flex items-center gap-1.5 font-medium">
            <CheckCircle2 size={13} /> Detected {topics.length} topic(s) from the syllabus
          </div>
          <p className="text-emerald-600">{topics.map((t) => t.name).join(", ")}</p>
        </div>
      )}

      {!subjectName && (
        <p className="mt-2 text-xs text-slate-500">Enter a subject name above to enable syllabus upload.</p>
      )}
    </div>
  );
}

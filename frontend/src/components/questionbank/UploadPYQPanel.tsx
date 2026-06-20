import { useState, type ChangeEvent } from "react";
import { Upload } from "lucide-react";
import { usePYQStore } from "../../stores/usePYQStore";

export function UploadPYQPanel({ subjectName }: { subjectName: string }) {
  const { uploadPYQ, isLoading, error } = usePYQStore();
  const [year, setYear] = useState<number>(new Date().getFullYear());

  async function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file || !subjectName) return;
    await uploadPYQ(file, year, subjectName);
    e.target.value = "";
  }

  return (
    <div className="mb-4 flex flex-wrap items-end gap-2 rounded-xl border border-slate-200 bg-white p-3">
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-600">Year</label>
        <input
          type="number"
          value={year}
          onChange={(e) => setYear(Number(e.target.value))}
          className="w-24 rounded-lg border border-slate-300 px-2 py-1.5 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
        />
      </div>
      <label
        className={`flex cursor-pointer items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
          subjectName ? "bg-brand-600 text-white hover:bg-brand-700" : "cursor-not-allowed bg-slate-200 text-slate-400"
        }`}
      >
        <Upload size={14} />
        {isLoading ? "Uploading…" : "Upload PYQ"}
        <input
          type="file"
          accept=".pdf,.png,.jpg,.jpeg"
          disabled={!subjectName || isLoading}
          onChange={handleFileChange}
          className="hidden"
        />
      </label>
      {error && <span className="text-xs text-red-600">{error}</span>}
    </div>
  );
}

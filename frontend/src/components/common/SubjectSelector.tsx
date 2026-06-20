interface SubjectSelectorProps {
  value: string;
  onChange: (value: string) => void;
}

/**
 * Subject-name input shared across Syllabus/PYQ/Weightage/StudyPlan pages.
 * Students type the subject name they know (e.g. "Operating Systems")
 * instead of needing to know or paste an internal subject ID — the
 * backend resolves the name to the right subject automatically.
 */
export function SubjectSelector({ value, onChange }: SubjectSelectorProps) {
  return (
    <div className="mb-4 max-w-xs">
      <label className="mb-1.5 block text-sm font-medium text-slate-700">Subject</label>
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="e.g. Operating Systems"
        className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
      />
      <p className="mt-1 text-xs text-slate-500">
        Type the subject name. If it's new, upload a syllabus for it first so topics can be detected.
      </p>
    </div>
  );
}

import { useEffect, useState } from "react";
import { Search, Repeat, FileQuestion } from "lucide-react";
import { BasePanel } from "../../components/common/BasePanel";
import { EmptyState } from "../../components/common/Feedback";
import { usePYQStore } from "../../stores/usePYQStore";
import type { Question } from "../../models/Question";

function QuestionRow({ question }: { question: Question }) {
  return (
    <li className="rounded-xl border border-slate-200 bg-white px-4 py-3">
      <div className="flex items-start justify-between gap-3">
        <p className="text-sm text-slate-800">{question.text}</p>
        {question.isRepeated && (
          <span className="flex items-center gap-1 rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-amber-600">
            <Repeat size={12} /> Repeated
          </span>
        )}
      </div>
      <div className="mt-2 flex items-center gap-3 text-xs text-slate-500">
        <span>Year: {question.year}</span>
        {question.marks > 0 && <span>· {question.marks} marks</span>}
      </div>
    </li>
  );
}

export function QuestionBankPanel({ subjectName }: { subjectName?: string }) {
  const { questions, isLoading, error, activeFilters, applyFilter, fetchQuestions } = usePYQStore();
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    if (subjectName) {
      applyFilter({ subjectName });
    } else {
      void fetchQuestions();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [subjectName]);

  function handleSearch(q: string) {
    setSearchQuery(q);
    applyFilter({ keyword: q || undefined });
  }

  function handleFilterChange(filter: Partial<typeof activeFilters>) {
    applyFilter(filter);
  }

  return (
    <BasePanel
      title="Question bank"
      description="Browse, search, and filter previous-year questions extracted from your uploads."
      isLoading={isLoading}
      error={error}
    >
      <div className="mb-4 flex flex-col gap-2 sm:flex-row">
        <div className="relative flex-1">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
            placeholder="Search questions…"
            className="w-full rounded-xl border border-slate-300 py-2 pl-9 pr-3 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
          />
        </div>
        <input
          type="number"
          placeholder="Year"
          value={activeFilters.year ?? ""}
          onChange={(e) =>
            handleFilterChange({ year: e.target.value ? Number(e.target.value) : undefined })
          }
          className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100 sm:w-28"
        />
      </div>

      {questions.length === 0 ? (
        <EmptyState
          title="No questions found"
          description="Upload previous-year question papers to build your question bank."
          icon={<FileQuestion size={28} />}
        />
      ) : (
        <ul className="space-y-2">
          {questions.map((q) => (
            <QuestionRow key={q.id} question={q} />
          ))}
        </ul>
      )}
    </BasePanel>
  );
}

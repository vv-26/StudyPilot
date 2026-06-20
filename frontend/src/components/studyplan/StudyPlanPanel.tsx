import { useState, type FormEvent } from "react";
import { CalendarDays, ListChecks, CheckCircle2, Circle, Clock } from "lucide-react";
import { BasePanel } from "../../components/common/BasePanel";
import { EmptyState } from "../../components/common/Feedback";
import { useStudyPlanStore } from "../../stores/useStudyPlanStore";
import type { PlanRequest } from "../../types/api";
import type { DayEntry } from "../../models/StudyPlan";

function groupByDate(entries: DayEntry[]): Record<string, DayEntry[]> {
  return entries.reduce<Record<string, DayEntry[]>>((acc, entry) => {
    const key = entry.dueDate.toLocaleDateString(undefined, {
      weekday: "short",
      month: "short",
      day: "numeric",
    });
    acc[key] = acc[key] ?? [];
    acc[key].push(entry);
    return acc;
  }, {});
}

export function StudyPlanPanel({ subjectNames }: { subjectNames: string[] }) {
  const { activePlan, isGenerating, error, generate, markComplete } = useStudyPlanStore();
  const [viewMode, setViewMode] = useState<"calendar" | "list">("list");
  const [examDate, setExamDate] = useState<string>("");
  const [dailyHours, setDailyHours] = useState<number>(2);

  async function handleGenerate(e: FormEvent) {
    e.preventDefault();
    if (!examDate) return;
    const req: PlanRequest = {
      examDate,
      dailyHours,
      subjects: subjectNames,
      planName: "My Study Plan",
    };
    await generate(req);
  }

  function handleMarkComplete(taskId: string) {
    // The backend expects a topic_id; for this UI we use the task id as a
    // stand-in identifier mapped server-side via the task → sub-topic link.
    void markComplete(taskId);
  }

  function renderDayEntry(entry: DayEntry) {
    const isDone = entry.state === "done";
    return (
      <li
        key={entry.taskId}
        className="flex items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3"
      >
        <div className="flex items-center gap-3">
          <button onClick={() => handleMarkComplete(entry.taskId)} className="shrink-0">
            {isDone ? (
              <CheckCircle2 size={18} className="text-emerald-500" />
            ) : (
              <Circle size={18} className="text-slate-300" />
            )}
          </button>
          <div>
            <p className={`text-sm font-medium ${isDone ? "text-slate-400 line-through" : "text-slate-800"}`}>
              {entry.task}
            </p>
            <p className="flex items-center gap-1 text-xs text-slate-500">
              <Clock size={11} /> {entry.estimatedTime}h
            </p>
          </div>
        </div>
      </li>
    );
  }

  return (
    <BasePanel
      title="Study planner"
      description="Generate an exam-focused, day-by-day schedule based on topic weightage."
      isLoading={isGenerating}
      error={error}
      actions={
        activePlan && (
          <div className="flex items-center gap-1 rounded-lg border border-slate-200 p-0.5">
            <button
              onClick={() => setViewMode("list")}
              className={`rounded-md p-1.5 ${viewMode === "list" ? "bg-brand-100 text-brand-600" : "text-slate-400"}`}
            >
              <ListChecks size={15} />
            </button>
            <button
              onClick={() => setViewMode("calendar")}
              className={`rounded-md p-1.5 ${viewMode === "calendar" ? "bg-brand-100 text-brand-600" : "text-slate-400"}`}
            >
              <CalendarDays size={15} />
            </button>
          </div>
        )
      }
    >
      {!activePlan ? (
        <form onSubmit={handleGenerate} className="space-y-4">
          <div>
            <label className="mb-1.5 block text-sm font-medium text-slate-700">Exam date</label>
            <input
              type="date"
              value={examDate}
              onChange={(e) => setExamDate(e.target.value)}
              required
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-sm font-medium text-slate-700">
              Daily study hours
            </label>
            <input
              type="number"
              min={0.5}
              max={24}
              step={0.5}
              value={dailyHours}
              onChange={(e) => setDailyHours(Number(e.target.value))}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
            />
          </div>
          {subjectNames.length === 0 ? (
            <EmptyState
              title="No subjects selected"
              description="Upload study materials and PYQs for at least one subject to generate a plan."
              icon={<CalendarDays size={28} />}
            />
          ) : (
            <button
              type="submit"
              disabled={isGenerating}
              className="w-full rounded-xl bg-brand-600 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-brand-700 disabled:opacity-50"
            >
              {isGenerating ? "Generating…" : "Generate study plan"}
            </button>
          )}
        </form>
      ) : (
        <div className="space-y-5">
          <div className="rounded-xl border border-brand-100 bg-brand-50 px-4 py-3">
            <div className="flex items-center justify-between">
              <p className="text-sm font-semibold text-brand-700">{activePlan.planName}</p>
              <span className="text-sm font-medium text-brand-600">
                {activePlan.completionPct.toFixed(0)}% complete
              </span>
            </div>
            <div className="mt-2 h-2 w-full rounded-full bg-brand-100">
              <div
                className="h-2 rounded-full bg-brand-500 transition-all"
                style={{ width: `${activePlan.completionPct}%` }}
              />
            </div>
          </div>

          {activePlan.dailyEntries.length === 0 ? (
            <EmptyState
              title="No tasks yet"
              description="Your study plan didn't generate any tasks. Try uploading PYQs first."
              icon={<ListChecks size={28} />}
            />
          ) : viewMode === "list" ? (
            <ul className="space-y-2">{activePlan.dailyEntries.map(renderDayEntry)}</ul>
          ) : (
            <div className="space-y-4">
              {Object.entries(groupByDate(activePlan.dailyEntries)).map(([date, entries]) => (
                <div key={date}>
                  <h4 className="mb-2 text-sm font-semibold text-slate-700">{date}</h4>
                  <ul className="space-y-2">{entries.map(renderDayEntry)}</ul>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </BasePanel>
  );
}

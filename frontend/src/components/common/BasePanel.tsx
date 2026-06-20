import type { ReactNode } from "react";
import { Spinner, ErrorBanner } from "../../components/common/Feedback";

/**
 * BasePanel — shared chrome for panel components: title bar, loading
 * overlay, and error banner. Concrete panels (UploadPanel, ChatPanel,
 * QuestionBankPanel, WeightageChart, StudyPlanPanel) wrap their content
 * in this component instead of re-implementing loading/error handling.
 */
interface BasePanelProps {
  title: string;
  description?: string;
  isLoading?: boolean;
  error?: string | null;
  actions?: ReactNode;
  children: ReactNode;
}

export function BasePanel({ title, description, isLoading, error, actions, children }: BasePanelProps) {
  return (
    <section className="flex h-full flex-col">
      <header className="mb-4 flex items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-display font-semibold text-slate-900">{title}</h2>
          {description && <p className="mt-1 text-sm text-slate-500">{description}</p>}
        </div>
        <div className="flex items-center gap-2">
          {isLoading && <Spinner size={18} />}
          {actions}
        </div>
      </header>
      <ErrorBanner message={error ?? null} />
      <div className="flex-1">{children}</div>
    </section>
  );
}

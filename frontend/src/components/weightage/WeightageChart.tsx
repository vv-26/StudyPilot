import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  PieChart,
  Pie,
  Legend,
} from "recharts";
import { BarChart3, PieChart as PieIcon } from "lucide-react";
import { BasePanel } from "../../components/common/BasePanel";
import { EmptyState } from "../../components/common/Feedback";
import { usePYQStore } from "../../stores/usePYQStore";
import type { Topic } from "../../models/Topic";

const COLORS = ["#3f6cf7", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4", "#ec4899", "#84cc16"];

interface ChartDatum {
  name: string;
  weightage: number;
  frequency: number;
}

export function WeightageChart({ subjectName }: { subjectName: string }) {
  const { topics, isLoading, error, fetchWeightage, getTopicsSorted } = usePYQStore();
  const [chartType, setChartType] = useState<"bar" | "pie">("bar");
  const [selectedTopic, setSelectedTopic] = useState<Topic | null>(null);

  useEffect(() => {
    if (subjectName) void fetchWeightage(subjectName);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [subjectName]);

  function buildChartData(): ChartDatum[] {
    return getTopicsSorted().map((t) => ({
      name: t.name,
      weightage: Math.round(t.weightage * 100),
      frequency: t.frequency,
    }));
  }

  function handleBarClick(data: { name: string }) {
    const topic = topics.find((t) => t.name === data.name) ?? null;
    setSelectedTopic(topic);
  }

  const data = buildChartData();

  return (
    <BasePanel
      title="Topic weightage"
      description="Frequency-based importance of each topic across uploaded PYQs."
      isLoading={isLoading}
      error={error}
      actions={
        <div className="flex items-center gap-1 rounded-lg border border-slate-200 p-0.5">
          <button
            onClick={() => setChartType("bar")}
            className={`rounded-md p-1.5 ${chartType === "bar" ? "bg-brand-100 text-brand-600" : "text-slate-400"}`}
          >
            <BarChart3 size={15} />
          </button>
          <button
            onClick={() => setChartType("pie")}
            className={`rounded-md p-1.5 ${chartType === "pie" ? "bg-brand-100 text-brand-600" : "text-slate-400"}`}
          >
            <PieIcon size={15} />
          </button>
        </div>
      }
    >
      {data.length === 0 ? (
        <EmptyState
          title="No weightage data yet"
          description="Upload PYQs for this subject to see which topics matter most."
          icon={<BarChart3 size={28} />}
        />
      ) : (
        <div className="space-y-4">
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              {chartType === "bar" ? (
                <BarChart data={data} layout="vertical" margin={{ left: 8, right: 16 }}>
                  <XAxis type="number" tick={{ fontSize: 12 }} unit="%" />
                  <YAxis dataKey="name" type="category" tick={{ fontSize: 12 }} width={120} />
                  <Tooltip />
                  <Bar dataKey="weightage" radius={[0, 6, 6, 0]} onClick={handleBarClick} cursor="pointer">
                    {data.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              ) : (
                <PieChart>
                  <Pie
                    data={data}
                    dataKey="weightage"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    label={(entry) => `${entry.name} (${entry.weightage}%)`}
                    onClick={handleBarClick}
                  >
                    {data.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} cursor="pointer" />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              )}
            </ResponsiveContainer>
          </div>

          {selectedTopic && (
            <div className="rounded-xl border border-brand-100 bg-brand-50 px-4 py-3 text-sm">
              <p className="font-semibold text-brand-700">{selectedTopic.name}</p>
              <p className="mt-1 text-brand-600">
                Appears in {selectedTopic.frequency} question(s) ·{" "}
                {Math.round(selectedTopic.weightage * 100)}% of total weightage
              </p>
            </div>
          )}
        </div>
      )}
    </BasePanel>
  );
}

import { useState } from "react";
import { SubjectSelector } from "../components/common/SubjectSelector";
import { WeightageChart } from "../components/weightage/WeightageChart";
import { EmptyState } from "../components/common/Feedback";
import { BarChart3 } from "lucide-react";

export function WeightagePage() {
  const [subjectName, setSubjectName] = useState("");

  return (
    <div>
      <SubjectSelector value={subjectName} onChange={setSubjectName} />
      {subjectName ? (
        <WeightageChart subjectName={subjectName} />
      ) : (
        <EmptyState
          title="Select a subject"
          description="Enter a subject name to view its topic-wise weightage analytics."
          icon={<BarChart3 size={28} />}
        />
      )}
    </div>
  );
}

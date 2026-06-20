import { useState } from "react";
import { SubjectSelector } from "../components/common/SubjectSelector";
import { StudyPlanPanel } from "../components/studyplan/StudyPlanPanel";

export function StudyPlanPage() {
  const [subjectName, setSubjectName] = useState("");

  return (
    <div>
      <SubjectSelector value={subjectName} onChange={setSubjectName} />
      <StudyPlanPanel subjectNames={subjectName ? [subjectName] : []} />
    </div>
  );
}

import { useState } from "react";
import { SubjectSelector } from "../components/common/SubjectSelector";
import { SyllabusUploadPanel } from "../components/questionbank/SyllabusUploadPanel";
import { UploadPYQPanel } from "../components/questionbank/UploadPYQPanel";
import { QuestionBankPanel } from "../components/questionbank/QuestionBankPanel";

export function QuestionBankPage() {
  const [subjectName, setSubjectName] = useState("");

  return (
    <div>
      <SubjectSelector value={subjectName} onChange={setSubjectName} />
      <SyllabusUploadPanel subjectName={subjectName} />
      <UploadPYQPanel subjectName={subjectName} />
      <QuestionBankPanel subjectName={subjectName || undefined} />
    </div>
  );
}

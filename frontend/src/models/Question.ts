export type QuestionType = "short" | "long" | "mcq" | "unknown";

export interface Question {
  id: string;
  text: string;
  topicId: string;
  year: number;
  marks: number;
  questionType: QuestionType;
  isRepeated: boolean;
}

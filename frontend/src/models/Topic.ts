export interface Topic {
  id: string;
  subjectId: string;
  name: string;
  weightage: number;
  frequency: number;
  estimatedHours?: number;
}

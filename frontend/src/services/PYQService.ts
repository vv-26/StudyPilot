import { BaseService } from "../services/BaseService";
import type { Question, QuestionType } from "../models/Question";
import type { Topic } from "../models/Topic";
import type { QuestionFilter } from "../types/api";

interface QuestionApiResponse {
  question_id: string;
  topic_id: string;
  text: string;
  year: number;
  marks: number;
  is_repeated: boolean;
}

interface TopicApiResponse {
  topic_id: string;
  subject_id: string;
  topic_name: string;
  frequency: number;
  weightage_score: number;
}

function mapQuestion(q: QuestionApiResponse): Question {
  return {
    id: q.question_id,
    text: q.text,
    topicId: q.topic_id,
    year: q.year,
    marks: q.marks,
    questionType: "unknown" as QuestionType,
    isRepeated: q.is_repeated,
  };
}

function mapTopic(t: TopicApiResponse): Topic {
  return {
    id: t.topic_id,
    subjectId: t.subject_id,
    name: t.topic_name,
    weightage: t.weightage_score,
    frequency: t.frequency,
  };
}

export class PYQService extends BaseService<Question> {
  constructor(baseUrl: string) {
    super(baseUrl);
  }

  /** subjectName is the human-readable subject name (e.g. "Operating Systems"),
   * not an internal ID — the backend resolves it. */
  async uploadPYQ(file: File, year: number, subjectName: string): Promise<void> {
    try {
      const formData = new FormData();
      formData.append("file", file);
      await this.httpClient.post("/pyq/upload", formData, {
        params: { year, subject_name: subjectName },
        headers: { "Content-Type": "multipart/form-data" },
      });
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getQuestionBank(filters: QuestionFilter): Promise<Question[]> {
    try {
      const { data } = await this.httpClient.get<QuestionApiResponse[]>("/pyq/questions", {
        params: {
          topic_id: filters.topicId,
          subject_name: filters.subjectName,
          year: filters.year,
          keyword: filters.keyword,
        },
      });
      return data.map(mapQuestion);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getWeightageData(subjectName: string): Promise<Topic[]> {
    try {
      const { data } = await this.httpClient.get<TopicApiResponse[]>("/pyq/weightage", {
        params: { subject_name: subjectName },
      });
      return data.map(mapTopic);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getRepeatedQuestions(subjectName: string): Promise<Question[]> {
    try {
      const { data } = await this.httpClient.get<QuestionApiResponse[]>("/pyq/repeated", {
        params: { subject_name: subjectName },
      });
      return data.map(mapQuestion);
    } catch (error) {
      return this.handleError(error);
    }
  }

  /** Upload a syllabus document so topics/sub-topics are auto-populated for this subject. */
  async uploadSyllabus(file: File, subjectName: string): Promise<Topic[]> {
    try {
      const formData = new FormData();
      formData.append("file", file);
      const { data } = await this.httpClient.post<TopicApiResponse[]>("/syllabus/upload", formData, {
        params: { subject_name: subjectName },
        headers: { "Content-Type": "multipart/form-data" },
      });
      return data.map(mapTopic);
    } catch (error) {
      return this.handleError(error);
    }
  }
}

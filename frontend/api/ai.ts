import type { AIExplainResponse, QuestionTranslation } from "../types/api";
import { request } from "../utils/request";

export function fetchAIExplanation(payload: {
  question_id: number;
  user_answer: string;
  context?: string;
}) {
  return request<AIExplainResponse>({
    url: "/ai/explain",
    method: "POST",
    data: payload,
  });
}

export function translateQuestion(payload: {
  question_id: number;
  target_language?: string;
}) {
  return request<QuestionTranslation>({
    url: "/ai/translate-question",
    method: "POST",
    data: payload,
  });
}

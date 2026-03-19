import type { AIExplainResponse } from "../types/api";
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

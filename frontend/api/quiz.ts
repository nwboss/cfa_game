import type { Question, QuestionResult } from "../types/api";
import { request } from "../utils/request";

export function fetchNextQuestion(userId: string, subject?: string) {
  const subjectQuery = subject ? `&subject=${encodeURIComponent(subject)}` : "";
  return request<Question>({
    url: `/quiz/next?user_id=${encodeURIComponent(userId)}${subjectQuery}`,
  });
}

export function submitQuestion(payload: {
  question_id: number;
  user_id: string;
  user_answer: string;
}) {
  return request<QuestionResult>({
    url: "/quiz/submit",
    method: "POST",
    data: payload,
  });
}

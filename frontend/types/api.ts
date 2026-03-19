export interface Question {
  id: number;
  subject: string;
  difficulty: string;
  content: string;
  options: Record<string, string>;
  concept_id?: number | null;
}

export interface QuestionResult {
  question_id: number;
  user_answer: string;
  correct_answer: string;
  is_correct: boolean;
  explanation_hint: string;
  xp_gained: number;
  gold_gained: number;
  hp_change: number;
  battle_event: string;
  mentor_message: string;
}

export interface AIExplainResponse {
  question_id: number;
  subject: string;
  question_content: string;
  user_answer: string;
  correct_answer: string;
  options: Record<string, string>;
  explanation: string;
}

export interface QuestionTranslation {
  question_id: number;
  subject: string;
  target_language: string;
  translated_content: string;
  translated_options: Record<string, string>;
}

export interface SubjectStatus {
  key: string;
  name: string;
  stat_name: string;
  description: string;
  total_questions: number;
  answered: number;
  correct: number;
  accuracy: number;
  recommended: boolean;
  unlocked: boolean;
}

export interface PlayerProfile {
  user_id: string;
  display_name: string;
  level: number;
  title: string;
  xp: number;
  gold: number;
  total_answered: number;
  total_correct: number;
  accuracy: number;
}

export interface GameDashboard {
  profile: PlayerProfile;
  subjects: SubjectStatus[];
  current_arc: string;
}

export interface UserProfile {
  user_id: string;
  display_name: string;
  created_at: string;
  last_login_at: string;
}

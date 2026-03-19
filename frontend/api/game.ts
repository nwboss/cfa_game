import type { GameDashboard } from "../types/api";
import { request } from "../utils/request";

export function fetchGameDashboard(userId: string) {
  return request<GameDashboard>({
    url: `/game/dashboard?user_id=${encodeURIComponent(userId)}`,
  });
}

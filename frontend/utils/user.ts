import type { UserProfile } from "../types/api";

const ACTIVE_USER_KEY = "cfa-active-user-id";

export function getActiveUserId() {
  return window.localStorage.getItem(ACTIVE_USER_KEY) || "";
}

export function setActiveUserId(userId: string) {
  if (!userId) {
    window.localStorage.removeItem(ACTIVE_USER_KEY);
    return;
  }
  window.localStorage.setItem(ACTIVE_USER_KEY, userId);
}

export function syncActiveUser(users: UserProfile[]) {
  const activeUserId = getActiveUserId();
  const matched = users.find((item) => item.user_id == activeUserId);
  if (matched) {
    return matched;
  }

  const fallback = users[0] || null;
  if (fallback) {
    setActiveUserId(fallback.user_id);
  }
  return fallback;
}

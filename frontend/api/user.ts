import type { UserProfile } from "../types/api";
import { request } from "../utils/request";

export function fetchUsers() {
  return request<UserProfile[]>({
    url: "/users",
  });
}

export function loginUser(payload: { user_id?: string; display_name?: string }) {
  return request<UserProfile>({
    url: "/users/login",
    method: "POST",
    data: payload,
  });
}

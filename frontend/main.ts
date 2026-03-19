import { createApp } from "vue";

import App from "./App.vue";

declare global {
  interface Window {
    __CFA_DEBUG_STATE__?: Record<string, unknown>;
    uni: {
      request: (options: {
        url: string;
        method?: string;
        data?: Record<string, unknown>;
        success?: (res: { statusCode: number; data: unknown }) => void;
        fail?: (error: unknown) => void;
      }) => void;
      navigateTo: (options: { url: string }) => void;
      setStorageSync: (key: string, value: unknown) => void;
      getStorageSync: (key: string) => unknown;
    };
  }

  const uni: Window["uni"];
}

function currentRoutePayload() {
  const hash = window.location.hash || "#/";
  const queryString = hash.includes("?") ? hash.slice(hash.indexOf("?") + 1) : "";
  const query = Object.fromEntries(new URLSearchParams(queryString).entries());
  return {
    route: hash.split("?")[0],
    query,
    debug: window.__CFA_DEBUG_STATE__ || null,
    note: "origin at top-left; x grows right, y grows down; route reflects visible screen",
  };
}

function mapMiniUrlToHash(url: string) {
  if (url.startsWith("/pages/quiz/index")) {
    return `#/${url.replace("/pages/quiz/index", "quiz")}`;
  }
  if (url.startsWith("/pages/explain/index")) {
    return `#/${url.replace("/pages/explain/index", "explain")}`;
  }
  return "#/";
}

window.uni = {
  request({ url, method = "GET", data, success, fail }) {
    fetch(url, {
      method,
      headers: {
        "Content-Type": "application/json",
      },
      body: method === "GET" ? undefined : JSON.stringify(data || {}),
    })
      .then(async (response) => {
        const payload = await response.json().catch(() => null);
        success?.({
          statusCode: response.status,
          data: payload,
        });
      })
      .catch((error) => {
        fail?.(error);
      });
  },
  navigateTo({ url }) {
    window.location.hash = mapMiniUrlToHash(url);
  },
  setStorageSync(key, value) {
    window.localStorage.setItem(key, JSON.stringify(value));
  },
  getStorageSync(key) {
    const raw = window.localStorage.getItem(key);
    if (!raw) {
      return "";
    }
    try {
      return JSON.parse(raw);
    } catch {
      return raw;
    }
  },
};

Object.assign(globalThis, { uni: window.uni });

window.render_game_to_text = () => JSON.stringify(currentRoutePayload());
window.advanceTime = (_ms: number) => {
  window.dispatchEvent(new CustomEvent("cfa-advance-time"));
};

createApp(App).mount("#app");

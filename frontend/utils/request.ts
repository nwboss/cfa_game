function resolveBaseUrl() {
  if (typeof window !== "undefined" && window.location?.hostname) {
    return `http://${window.location.hostname}:8508/api/v1`;
  }
  return "http://127.0.0.1:8508/api/v1";
}

const BASE_URL = resolveBaseUrl();

type HttpMethod = "GET" | "POST";

interface RequestOptions<T> {
  url: string;
  method?: HttpMethod;
  data?: Record<string, unknown>;
}

export function request<T>({ url, method = "GET", data }: RequestOptions<T>) {
  return new Promise<T>((resolve, reject) => {
    uni.request({
      url: `${BASE_URL}${url}`,
      method,
      data,
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data as T);
          return;
        }
        reject(res.data);
      },
      fail: reject,
    });
  });
}

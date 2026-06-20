import axios, { type AxiosInstance } from "axios";

/**
 * Creates a pre-configured Axios instance. A request interceptor attaches
 * the JWT (read from localStorage) to every outgoing request.
 */
export function createHttpClient(baseUrl: string): AxiosInstance {
  const client = axios.create({ baseURL: baseUrl });

  client.interceptors.request.use((config) => {
    const token = localStorage.getItem("studypilot_token");
    if (token) {
      config.headers = config.headers ?? {};
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  return client;
}

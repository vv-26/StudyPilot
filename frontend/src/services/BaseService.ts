import { type AxiosInstance, type AxiosError } from "axios";
import { createHttpClient } from "../services/httpClient";

/**
 * BaseService<T> — abstract base for all API client services.
 * Holds the shared Axios instance and provides common error handling.
 */
export abstract class BaseService<T = unknown> {
  protected baseUrl: string;
  protected httpClient: AxiosInstance;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
    this.httpClient = createHttpClient(baseUrl);
  }

  /**
   * Normalizes Axios errors into a consistent Error with a readable message.
   */
  protected handleError(error: unknown): never {
    const axiosError = error as AxiosError<{ detail?: string }>;
    const message =
      axiosError.response?.data?.detail ??
      axiosError.message ??
      "An unexpected error occurred.";
    throw new Error(message);
  }

  /** Hook for subclasses needing to set/clear an Authorization header manually. */
  protected setAuthHeader(token: string | null): void {
    if (token) {
      this.httpClient.defaults.headers.common.Authorization = `Bearer ${token}`;
    } else {
      delete this.httpClient.defaults.headers.common.Authorization;
    }
  }

  // Marker to keep the generic parameter referenced (subclasses define their
  // own resource-specific types via T where useful).
  protected _typeMarker?: T;
}

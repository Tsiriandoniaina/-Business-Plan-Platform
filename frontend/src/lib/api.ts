import axios, {
  AxiosError,
  type InternalAxiosRequestConfig,
} from "axios";

import { useAuthStore } from "../store/authStore";
import type { ApiErrorBody } from "../types";

/**
 * En développement, les requêtes /api sont envoyées
 * au backend Flask par le proxy Vite.
 *
 * Frontend :
 *   http://localhost:5173
 *
 * Backend :
 *   http://localhost:5000
 *
 * Le navigateur ne contacte donc pas directement le backend.
 */
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "/api",
  headers: {
    "Content-Type": "application/json",
  },
});

/**
 * Ajoute automatiquement le JWT aux requêtes authentifiées.
 */
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = useAuthStore.getState().accessToken;

    if (token) {
      config.headers = config.headers ?? {};
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  }
);

let refreshPromise: Promise<string | null> | null = null;

/**
 * Rafraîchit le token d'accès.
 */
async function refreshAccessToken(): Promise<string | null> {
  const refreshToken = useAuthStore.getState().refreshToken;

  if (!refreshToken) {
    return null;
  }

  try {
    const res = await api.post(
      "/auth/refresh",
      {},
      {
        headers: {
          Authorization: `Bearer ${refreshToken}`,
        },
      }
    );

    const newToken = res.data?.data?.access_token as string | undefined;

    if (!newToken) {
      throw new Error("Nouveau token d'accès absent de la réponse.");
    }

    useAuthStore.getState().setAccessToken(newToken);

    return newToken;
  } catch {
    useAuthStore.getState().logout();
    return null;
  }
}

/**
 * Si une requête retourne 401 :
 * 1. rafraîchit le token ;
 * 2. rejoue automatiquement la requête.
 */
api.interceptors.response.use(
  (response) => response,

  async (error: AxiosError) => {
    const original = error.config as
      | (InternalAxiosRequestConfig & { _retry?: boolean })
      | undefined;

    if (
      error.response?.status === 401 &&
      original &&
      !original._retry
    ) {
      original._retry = true;

      if (!refreshPromise) {
        refreshPromise = refreshAccessToken().finally(() => {
          refreshPromise = null;
        });
      }

      const newToken = await refreshPromise;

      if (newToken) {
        original.headers = original.headers ?? {};
        original.headers.Authorization = `Bearer ${newToken}`;

        return api(original);
      }
    }

    return Promise.reject(error);
  }
);

/**
 * Extrait le message d'erreur envoyé par Flask.
 */
export function extractApiErrorMessage(
  err: unknown,
  fallback = "Une erreur est survenue"
): string {
  const axiosErr = err as AxiosError<ApiErrorBody>;

  return (
    axiosErr?.response?.data?.error?.message ||
    fallback
  );
}
import axios, { type AxiosRequestConfig } from 'axios';
import { tokenStore } from '@services/auth/token-store';

export const TRIAL_LIMIT_HIT_EVENT = 'trial-limit-hit';

export const httpClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true,
});

httpClient.interceptors.request.use((config) => {
  const token = tokenStore.getIdToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let _refreshPromise: Promise<string> | null = null;

httpClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config as AxiosRequestConfig & { _retried?: boolean };
    const isAuthRoute =
      originalRequest.url?.includes('/auth/refresh') ||
      originalRequest.url?.includes('/auth/login') ||
      originalRequest.url?.includes('/auth/register');

    if (error.response?.status === 402) {
      const data = error.response?.data as { code?: string; is_trial?: boolean } | undefined;
      const isTrialQuotaExceeded = data?.code === 'QUOTA_EXCEEDED' && data?.is_trial === true;

      if (isTrialQuotaExceeded) {
        window.dispatchEvent(new CustomEvent(TRIAL_LIMIT_HIT_EVENT, { detail: data }));
        return Promise.reject(error);
      }

      const isBillingPage = window.location.pathname.startsWith('/billing');
      if (!isBillingPage) {
        window.location.href = '/billing/plans';
      }
      return Promise.reject(error);
    }

    if (error.response?.status === 401 && !originalRequest._retried && !isAuthRoute) {
      originalRequest._retried = true;

      try {
        if (!_refreshPromise) {
          const { authService } = await import('@services/auth');
          _refreshPromise = authService.refresh().finally(() => {
            _refreshPromise = null;
          });
        }
        const newToken = await _refreshPromise;
        if (originalRequest.headers) {
          originalRequest.headers['Authorization'] = `Bearer ${newToken}`;
        }
        return httpClient(originalRequest);
      } catch {
        tokenStore.clearTokens();
        const isLoginPage = window.location.pathname.startsWith('/login');
        if (!isLoginPage) {
          window.location.href = '/login';
        }
      }
    }

    return Promise.reject(error);
  },
);

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { AxiosHeaders, type AxiosResponse, type InternalAxiosRequestConfig } from 'axios';
import { httpClient, TRIAL_LIMIT_HIT_EVENT } from '@services/http-client';
import { tokenStore } from '@services/auth/token-store';

vi.mock('@services/auth/token-store', () => ({
  tokenStore: {
    getIdToken: vi.fn(() => 'token-123'),
    clearTokens: vi.fn(),
  },
}));

function respondWith(status: number) {
  return (config: InternalAxiosRequestConfig): Promise<AxiosResponse> =>
    Promise.resolve({
      data: {},
      status,
      statusText: '',
      headers: {},
      config: { ...config, headers: config.headers ?? new AxiosHeaders() },
    });
}

function rejectWith(status: number) {
  return (config: InternalAxiosRequestConfig) =>
    Promise.reject({
      response: {
        status,
        data: {},
        statusText: '',
        headers: {},
        config: { ...config, headers: config.headers ?? new AxiosHeaders() },
      },
      config,
      isAxiosError: true,
    });
}

describe('httpClient response interceptor', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    delete (window as unknown as { location?: unknown }).location;
    (window as unknown as { location: { href: string; pathname: string } }).location = {
      href: '',
      pathname: '/dashboard',
    };
  });

  describe('403 responses', () => {
    it('rejects the request without clearing tokens or redirecting', async () => {
      // Arrange
      httpClient.defaults.adapter = rejectWith(403);

      // Act & Assert
      await expect(httpClient.get('/workspaces/ws-stale/contents')).rejects.toMatchObject({
        response: { status: 403 },
      });
      expect(tokenStore.clearTokens).not.toHaveBeenCalled();
      expect(window.location.href).toBe('');
    });
  });

  describe('402 responses', () => {
    it('redirects to /billing/plans for a non-trial QUOTA_EXCEEDED error', async () => {
      // Arrange
      httpClient.defaults.adapter = (config: InternalAxiosRequestConfig) =>
        Promise.reject({
          response: {
            status: 402,
            data: { code: 'QUOTA_EXCEEDED', is_trial: false, remaining: 0 },
            statusText: '',
            headers: {},
            config: { ...config, headers: config.headers ?? new AxiosHeaders() },
          },
          config,
          isAxiosError: true,
        });
      const listener = vi.fn();
      window.addEventListener(TRIAL_LIMIT_HIT_EVENT, listener);

      // Act & Assert
      await expect(httpClient.post('/content/generate')).rejects.toMatchObject({
        response: { status: 402 },
      });
      expect(window.location.href).toBe('/billing/plans');
      expect(listener).not.toHaveBeenCalled();

      window.removeEventListener(TRIAL_LIMIT_HIT_EVENT, listener);
    });

    it('does not redirect and dispatches TRIAL_LIMIT_HIT_EVENT for a trial QUOTA_EXCEEDED error', async () => {
      // Arrange
      httpClient.defaults.adapter = (config: InternalAxiosRequestConfig) =>
        Promise.reject({
          response: {
            status: 402,
            data: { code: 'QUOTA_EXCEEDED', is_trial: true, remaining: 0 },
            statusText: '',
            headers: {},
            config: { ...config, headers: config.headers ?? new AxiosHeaders() },
          },
          config,
          isAxiosError: true,
        });
      const listener = vi.fn();
      window.addEventListener(TRIAL_LIMIT_HIT_EVENT, listener);

      // Act & Assert
      await expect(httpClient.post('/content/generate')).rejects.toMatchObject({
        response: { status: 402 },
      });
      expect(window.location.href).toBe('');
      expect(listener).toHaveBeenCalledTimes(1);

      window.removeEventListener(TRIAL_LIMIT_HIT_EVENT, listener);
    });
  });

  describe('successful responses', () => {
    it('passes through unchanged', async () => {
      // Arrange
      httpClient.defaults.adapter = respondWith(200);

      // Act
      const response = await httpClient.get('/workspaces');

      // Assert
      expect(response.status).toBe(200);
    });
  });
});

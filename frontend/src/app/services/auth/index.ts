import type { User } from '@entities/user';
import { httpClient } from '@services/http-client';
import { tokenStore } from '@services/auth/token-store';

export const authService = {
  loginWithEmail,
  loginWithGoogle,
  register,
  logout,
  getMe,
  refresh,
};

async function loginWithEmail(email: string, password: string): Promise<User> {
  const { data } = await httpClient.post<User & { id_token: string }>('/auth/login', {
    email,
    password,
  });
  tokenStore.setTokens(data.id_token, data.sub);
  return { sub: data.sub, email: data.email };
}

function loginWithGoogle(): void {
  const origin = encodeURIComponent(window.location.origin);
  window.location.href = `${import.meta.env.VITE_API_URL}/auth/google?origin=${origin}`;
}

async function logout(): Promise<void> {
  try {
    await httpClient.post('/auth/logout');
  } finally {
    tokenStore.clearTokens();
  }
}

async function register(email: string, password: string, name: string): Promise<User> {
  const { data } = await httpClient.post<User & { id_token: string }>('/auth/register', {
    email,
    password,
    name,
  });
  tokenStore.setTokens(data.id_token, data.sub);
  return { sub: data.sub, email: data.email };
}

async function getMe(): Promise<User> {
  const { data } = await httpClient.get<User>('/auth/me');
  return data;
}

async function refresh(): Promise<string> {
  const { data } = await httpClient.post<{ id_token: string; expires_in: number }>(
    '/auth/refresh',
  );
  tokenStore.setIdToken(data.id_token);
  return data.id_token;
}

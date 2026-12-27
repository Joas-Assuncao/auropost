import { renderHook, waitFor, act } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useExternalApprovalModel } from '@pages/external-approval/model';

vi.mock('@services/public-http-client', () => ({
  publicHttpClient: {
    get: vi.fn(),
    post: vi.fn(),
  },
}));

const { publicHttpClient } = await import('@services/public-http-client');
const mockedGet = vi.mocked(publicHttpClient.get);
const mockedPost = vi.mocked(publicHttpClient.post);

const MOCK_PREVIEW = {
  content_title: 'Summer Campaign',
  content_caption: 'Caption text',
  thumbnail_url: 'https://cdn.example.com/img.jpg',
  platform: 'instagram',
  scheduled_at: '2026-08-01T10:00:00Z',
};

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

describe('Hook: useExternalApprovalModel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('returns loading state initially', () => {
    // Arrange
    mockedGet.mockReturnValue(new Promise(() => {}));
    const { result } = renderHook(() => useExternalApprovalModel('valid-token'), {
      wrapper: createWrapper(),
    });

    // Assert
    expect(result.current.linkState).toBe('loading');
    expect(result.current.preview).toBeNull();
  });

  it('returns valid state and preview data on success', async () => {
    // Arrange
    mockedGet.mockResolvedValue({ data: MOCK_PREVIEW });
    const { result } = renderHook(() => useExternalApprovalModel('valid-token'), {
      wrapper: createWrapper(),
    });

    // Assert
    await waitFor(() => expect(result.current.linkState).toBe('valid'));
    expect(result.current.preview?.content_title).toBe('Summer Campaign');
    expect(result.current.preview?.platform).toBe('instagram');
  });

  it('returns expired state when API returns 410', async () => {
    // Arrange
    mockedGet.mockRejectedValue({ response: { status: 410 } });
    const { result } = renderHook(() => useExternalApprovalModel('expired-token'), {
      wrapper: createWrapper(),
    });

    // Assert
    await waitFor(() => expect(result.current.linkState).toBe('expired'));
  });

  it('returns used state when API returns 409', async () => {
    // Arrange
    mockedGet.mockRejectedValue({ response: { status: 409 } });
    const { result } = renderHook(() => useExternalApprovalModel('used-token'), {
      wrapper: createWrapper(),
    });

    // Assert
    await waitFor(() => expect(result.current.linkState).toBe('used'));
  });

  it('returns invalid state on unknown error status', async () => {
    // Arrange
    mockedGet.mockRejectedValue({ response: { status: 404 } });
    const { result } = renderHook(() => useExternalApprovalModel('bad-token'), {
      wrapper: createWrapper(),
    });

    // Assert
    await waitFor(() => expect(result.current.linkState).toBe('invalid'));
  });

  it('returns decided state and captures decision after approve', async () => {
    // Arrange
    mockedGet.mockResolvedValue({ data: MOCK_PREVIEW });
    mockedPost.mockResolvedValue({ data: { status: 'scheduled', decision: 'approve' } });

    const { result } = renderHook(() => useExternalApprovalModel('valid-token'), {
      wrapper: createWrapper(),
    });
    await waitFor(() => expect(result.current.linkState).toBe('valid'));

    // Act
    await act(async () => {
      result.current.onDecide({
        decision: 'approve',
        name: 'Client',
        email: 'client@example.com',
      });
    });

    // Assert
    await waitFor(() => expect(result.current.linkState).toBe('decided'));
    expect(result.current.decision).toBe('approve');
  });

  it('returns decided state with reject decision', async () => {
    // Arrange
    mockedGet.mockResolvedValue({ data: MOCK_PREVIEW });
    mockedPost.mockResolvedValue({ data: { status: 'canceled', decision: 'reject' } });

    const { result } = renderHook(() => useExternalApprovalModel('valid-token'), {
      wrapper: createWrapper(),
    });
    await waitFor(() => expect(result.current.linkState).toBe('valid'));

    // Act
    await act(async () => {
      result.current.onDecide({
        decision: 'reject',
        name: 'Client',
        email: 'client@example.com',
        note: 'Not ready',
      });
    });

    // Assert
    await waitFor(() => expect(result.current.decision).toBe('reject'));
  });

  it('sets isSubmitting to true while mutation is pending', async () => {
    // Arrange
    mockedGet.mockResolvedValue({ data: MOCK_PREVIEW });
    let resolvePost: (v: unknown) => void;
    mockedPost.mockReturnValue(new Promise((resolve) => { resolvePost = resolve; }));

    const { result } = renderHook(() => useExternalApprovalModel('valid-token'), {
      wrapper: createWrapper(),
    });
    await waitFor(() => expect(result.current.linkState).toBe('valid'));

    // Act
    act(() => {
      result.current.onDecide({ decision: 'approve', name: 'A', email: 'a@a.com' });
    });

    // Assert
    await waitFor(() => expect(result.current.isSubmitting).toBe(true));

    // Cleanup
    act(() => resolvePost!({ data: {} }));
  });
});

import { renderHook, waitFor, act } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useEndTrial } from '@services/billing/hooks/use-end-trial';
import { billingService } from '@services/billing';
import { BILLING_QUERY_KEYS } from '@services/billing/hooks/query-keys';

vi.mock('@services/billing', () => ({
  billingService: {
    endTrial: vi.fn(),
    getPlans: vi.fn(),
    getSubscriptionData: vi.fn(),
    createPortalSession: vi.fn(),
    createCheckoutSession: vi.fn(),
    changePlan: vi.fn(),
  },
}));

const mockedEndTrial = vi.mocked(billingService.endTrial);

function createWrapper(queryClient: QueryClient) {
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

const MOCK_END_TRIAL_RESPONSE = { subscription_id: 'sub_1', status: 'active' };

describe('Hook: useEndTrial', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('returns endTrial function and initial pending state false', () => {
    // Arrange & Act
    const { result } = renderHook(() => useEndTrial(), {
      wrapper: createWrapper(new QueryClient()),
    });

    // Assert
    expect(typeof result.current.endTrial).toBe('function');
    expect(result.current.isPending).toBe(false);
    expect(result.current.error).toBeNull();
  });

  it('calls billingService.endTrial and invalidates the subscription query on success', async () => {
    // Arrange
    mockedEndTrial.mockResolvedValue(MOCK_END_TRIAL_RESPONSE);
    const queryClient = new QueryClient();
    const invalidateSpy = vi.spyOn(queryClient, 'invalidateQueries');
    const { result } = renderHook(() => useEndTrial(), {
      wrapper: createWrapper(queryClient),
    });

    // Act
    await act(async () => {
      await result.current.endTrial();
    });

    // Assert
    expect(mockedEndTrial).toHaveBeenCalledTimes(1);
    expect(invalidateSpy).toHaveBeenCalledWith({ queryKey: BILLING_QUERY_KEYS.subscription });
  });

  it('sets isPending true while the request is in flight', async () => {
    // Arrange
    let resolveEndTrial!: (v: typeof MOCK_END_TRIAL_RESPONSE) => void;
    mockedEndTrial.mockReturnValue(
      new Promise((resolve) => { resolveEndTrial = resolve; }),
    );
    const { result } = renderHook(() => useEndTrial(), {
      wrapper: createWrapper(new QueryClient()),
    });

    // Act
    act(() => {
      result.current.endTrial();
    });

    // Assert — pending while in-flight
    await waitFor(() => expect(result.current.isPending).toBe(true));

    // Cleanup
    act(() => resolveEndTrial!(MOCK_END_TRIAL_RESPONSE));
    await waitFor(() => expect(result.current.isPending).toBe(false));
  });

  it('exposes error when end trial fails', async () => {
    // Arrange
    const apiError = new Error('trial not active');
    mockedEndTrial.mockRejectedValue(apiError);
    const { result } = renderHook(() => useEndTrial(), {
      wrapper: createWrapper(new QueryClient()),
    });

    // Act
    await act(async () => {
      try {
        await result.current.endTrial();
      } catch {
        // expected
      }
    });

    // Assert
    await waitFor(() => expect(result.current.error).toBeTruthy());
  });
});

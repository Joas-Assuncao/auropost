import { renderHook, waitFor, act } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useCreateCheckout } from '@services/billing/hooks/use-create-checkout';
import { billingService } from '@services/billing';

vi.mock('@services/billing', () => ({
  billingService: {
    createCheckoutSession: vi.fn(),
    getPlans: vi.fn(),
    getSubscriptionData: vi.fn(),
    createPortalSession: vi.fn(),
    changePlan: vi.fn(),
  },
}));

const mockedCreateCheckout = vi.mocked(billingService.createCheckoutSession);

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

const MOCK_CHECKOUT_REQUEST = {
  plan_lookup_key: 'pro_monthly',
  success_url: 'https://app.example.com/billing/success',
  cancel_url: 'https://app.example.com/billing/plans',
};

const MOCK_CHECKOUT_RESPONSE = {
  checkout_url: 'https://checkout.stripe.com/pay/cs_test_123',
  session_id: 'cs_test_123',
};

describe('Hook: useCreateCheckout', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('returns createCheckout function and initial pending state false', () => {
    // Arrange & Act
    const { result } = renderHook(() => useCreateCheckout(), {
      wrapper: createWrapper(),
    });

    // Assert
    expect(typeof result.current.createCheckout).toBe('function');
    expect(result.current.isPending).toBe(false);
    expect(result.current.error).toBeNull();
  });

  it('calls billingService.createCheckoutSession with correct input', async () => {
    // Arrange
    mockedCreateCheckout.mockResolvedValue(MOCK_CHECKOUT_RESPONSE);
    const { result } = renderHook(() => useCreateCheckout(), {
      wrapper: createWrapper(),
    });

    // Act
    await act(async () => {
      await result.current.createCheckout(MOCK_CHECKOUT_REQUEST);
    });

    // Assert
    expect(mockedCreateCheckout).toHaveBeenCalledWith(MOCK_CHECKOUT_REQUEST);
    expect(mockedCreateCheckout).toHaveBeenCalledTimes(1);
  });

  it('returns checkout url on success', async () => {
    // Arrange
    mockedCreateCheckout.mockResolvedValue(MOCK_CHECKOUT_RESPONSE);
    const { result } = renderHook(() => useCreateCheckout(), {
      wrapper: createWrapper(),
    });

    // Act
    let checkoutResult: typeof MOCK_CHECKOUT_RESPONSE | undefined;
    await act(async () => {
      checkoutResult = await result.current.createCheckout(MOCK_CHECKOUT_REQUEST);
    });

    // Assert
    expect(checkoutResult?.checkout_url).toBe('https://checkout.stripe.com/pay/cs_test_123');
  });

  it('sets isPending true while request is in flight', async () => {
    // Arrange
    let resolveCheckout!: (v: typeof MOCK_CHECKOUT_RESPONSE) => void;
    mockedCreateCheckout.mockReturnValue(
      new Promise((resolve) => { resolveCheckout = resolve; })
    );

    const { result } = renderHook(() => useCreateCheckout(), {
      wrapper: createWrapper(),
    });

    // Act
    act(() => {
      result.current.createCheckout(MOCK_CHECKOUT_REQUEST);
    });

    // Assert — pending while in-flight
    await waitFor(() => expect(result.current.isPending).toBe(true));

    // Cleanup
    act(() => resolveCheckout!(MOCK_CHECKOUT_RESPONSE));
    await waitFor(() => expect(result.current.isPending).toBe(false));
  });

  it('exposes error when checkout fails', async () => {
    // Arrange
    const apiError = new Error('Payment service unavailable');
    mockedCreateCheckout.mockRejectedValue(apiError);

    const { result } = renderHook(() => useCreateCheckout(), {
      wrapper: createWrapper(),
    });

    // Act
    await act(async () => {
      try {
        await result.current.createCheckout(MOCK_CHECKOUT_REQUEST);
      } catch {
        // expected
      }
    });

    // Assert
    await waitFor(() => expect(result.current.error).toBeTruthy());
  });

  it('handles checkout with optional yearly plan lookup key', async () => {
    // Arrange
    const yearlyResponse = { checkout_url: 'https://stripe.com/yearly', session_id: 'cs_yearly' };
    mockedCreateCheckout.mockResolvedValue(yearlyResponse);
    const yearlyRequest = { plan_lookup_key: 'pro_yearly', success_url: 'https://app.example.com/success', cancel_url: 'https://app.example.com/cancel' };
    const { result } = renderHook(() => useCreateCheckout(), {
      wrapper: createWrapper(),
    });

    // Act
    await act(async () => {
      await result.current.createCheckout(yearlyRequest);
    });

    // Assert
    expect(mockedCreateCheckout).toHaveBeenCalledWith(yearlyRequest);
  });
});

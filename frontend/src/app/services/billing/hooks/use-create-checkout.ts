import { useMutation } from '@tanstack/react-query';
import { billingService } from '@services/billing';
import type { CheckoutSessionRequest } from '../types';

export function useCreateCheckout() {
  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: (input: CheckoutSessionRequest) => billingService.createCheckoutSession(input),
  });

  return { createCheckout: mutateAsync, isPending, error };
}

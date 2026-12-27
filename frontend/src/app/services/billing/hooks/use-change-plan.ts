import { useMutation, useQueryClient } from '@tanstack/react-query';
import { billingService } from '@services/billing';
import { BILLING_QUERY_KEYS } from './query-keys';
import type { SubscriptionChangeRequest } from '../types';

export function useChangePlan() {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: (input: SubscriptionChangeRequest) => billingService.changePlan(input),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: BILLING_QUERY_KEYS.subscription });
    },
  });

  return { changePlan: mutateAsync, isPending, error };
}

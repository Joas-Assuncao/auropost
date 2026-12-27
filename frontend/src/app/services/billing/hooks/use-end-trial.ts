import { useMutation, useQueryClient } from '@tanstack/react-query';
import { billingService } from '@services/billing';
import { BILLING_QUERY_KEYS } from './query-keys';

export function useEndTrial() {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: () => billingService.endTrial(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: BILLING_QUERY_KEYS.subscription });
    },
  });

  return { endTrial: mutateAsync, isPending, error };
}

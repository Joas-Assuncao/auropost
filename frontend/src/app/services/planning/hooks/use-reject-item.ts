import { useMutation, useQueryClient } from '@tanstack/react-query';
import { planningService } from '@services/planning';
import { PLANNING_QUERY_KEYS } from './query-keys';
import type { RejectItemRequest } from '../types';

export function useRejectItem(planId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ itemId, body }: { itemId: string; body: RejectItemRequest }) =>
      planningService.rejectItem(itemId, body),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: PLANNING_QUERY_KEYS.detail(planId) });
    },
  });
}

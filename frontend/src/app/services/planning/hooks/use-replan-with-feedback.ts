import { useMutation, useQueryClient } from '@tanstack/react-query';
import { planningService } from '@services/planning';
import { PLANNING_QUERY_KEYS } from './query-keys';
import type { ReplanWithFeedbackRequest } from '../types';

export function useReplanWithFeedback(planId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (body: ReplanWithFeedbackRequest) => planningService.replanWithFeedback(planId, body),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: PLANNING_QUERY_KEYS.detail(planId) });
    },
  });
}

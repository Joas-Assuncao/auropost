import { useQuery } from '@tanstack/react-query';
import { planningService } from '@services/planning';
import { PLANNING_QUERY_KEYS } from './query-keys';
import type { EditorialPlan } from '../types';

const GENERATING_STATUSES = ['pending', 'generating'];

export function usePlan(planId: string | undefined) {
  return useQuery<EditorialPlan>({
    queryKey: PLANNING_QUERY_KEYS.detail(planId!),
    queryFn: () => planningService.getPlan(planId!),
    enabled: !!planId,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (status && GENERATING_STATUSES.includes(status)) return 5000;
      return false;
    },
  });
}

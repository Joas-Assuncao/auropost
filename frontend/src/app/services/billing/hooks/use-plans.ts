import { useQuery } from '@tanstack/react-query';
import { billingService } from '@services/billing';
import { BILLING_QUERY_KEYS } from './query-keys';
import type { Plan } from '../types';

export function usePlans(): { plans: Plan[]; isLoading: boolean } {
  const { data, isLoading } = useQuery<Plan[]>({
    queryKey: BILLING_QUERY_KEYS.plans,
    queryFn: billingService.getPlans,
    staleTime: 5 * 60 * 1000,
  });

  return { plans: data ?? [], isLoading };
}

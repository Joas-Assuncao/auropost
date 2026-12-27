import { useQuery } from '@tanstack/react-query';
import { billingService, type SubscriptionData } from '@services/billing';
import { BILLING_QUERY_KEYS } from './query-keys';
import type { Subscription } from '../types';

export function useSubscription(): { subscription: Subscription | null; isLoading: boolean } {
  const { data, isLoading } = useQuery<SubscriptionData>({
    queryKey: BILLING_QUERY_KEYS.subscription,
    queryFn: billingService.getSubscriptionData,
    staleTime: 60 * 1000,
  });

  return { subscription: data?.subscription ?? null, isLoading };
}

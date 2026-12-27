import { useQuery } from '@tanstack/react-query';
import { performanceService } from '@services/performance';
import type { PerformanceOverview } from '@services/performance/types';
import { PERFORMANCE_QUERY_KEYS } from './query-keys';

export function usePerformanceOverview(workspaceId: string): {
  overview: PerformanceOverview | undefined;
  isLoading: boolean;
  error: unknown;
} {
  const { data, isLoading, error } = useQuery<PerformanceOverview>({
    queryKey: PERFORMANCE_QUERY_KEYS.overview(workspaceId),
    queryFn: () => performanceService.getOverview(workspaceId),
    enabled: Boolean(workspaceId),
    staleTime: 5 * 60 * 1000,
  });

  return { overview: data, isLoading, error };
}

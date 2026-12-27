import { useQuery } from '@tanstack/react-query';
import { planningService } from '@services/planning';
import { PLANNING_QUERY_KEYS } from './query-keys';
import type { EditorialPlansListResponse } from '../types';

export function useListPlans(workspaceId: string | undefined) {
  return useQuery<EditorialPlansListResponse>({
    queryKey: PLANNING_QUERY_KEYS.listByWorkspace(workspaceId!),
    queryFn: () => planningService.listByWorkspace(workspaceId!),
    enabled: !!workspaceId,
  });
}

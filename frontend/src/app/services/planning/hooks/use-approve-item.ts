import { useMutation, useQueryClient } from '@tanstack/react-query';
import { planningService } from '@services/planning';
import type { EditorialPlan } from '@services/planning/types';
import { PLANNING_QUERY_KEYS } from './query-keys';

export function useApproveItem(planId: string, workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (itemId: string) => planningService.approveItem(itemId),
    onSuccess: (data, itemId) => {
      queryClient.setQueryData<EditorialPlan>(PLANNING_QUERY_KEYS.detail(planId), (old) =>
        old
          ? {
              ...old,
              items: old.items?.map((item) =>
                item.id === itemId
                  ? {
                      ...item,
                      approval_status: 'approved' as const,
                      content: item.content
                        ? { ...item.content, status: data.status }
                        : item.content,
                    }
                  : item,
              ),
            }
          : old,
      );
      queryClient.invalidateQueries({ queryKey: PLANNING_QUERY_KEYS.detail(planId) });
      queryClient.invalidateQueries({ queryKey: PLANNING_QUERY_KEYS.listByWorkspace(workspaceId) });
    },
  });
}

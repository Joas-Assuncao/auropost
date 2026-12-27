import { useMutation, useQueryClient } from '@tanstack/react-query';

import { approvalService } from '@services/approval';
import { APPROVAL_QUERY_KEYS } from './query-keys';

export function useAssignApprovers(scheduleId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (userIds: string[]) =>
      approvalService.assignApprovers(scheduleId, { user_ids: userIds }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: APPROVAL_QUERY_KEYS.approvers(scheduleId) });
      queryClient.invalidateQueries({ queryKey: APPROVAL_QUERY_KEYS.events(scheduleId) });
    },
  });
}

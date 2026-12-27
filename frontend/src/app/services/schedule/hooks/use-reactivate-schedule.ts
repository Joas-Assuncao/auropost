import { useMutation, useQueryClient } from '@tanstack/react-query';

import { scheduleService } from '@services/schedule';
import { SCHEDULE_QUERY_KEYS } from './query-keys';

export function useReactivateSchedule(workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (scheduleId: string) => scheduleService.reactivate(scheduleId),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: SCHEDULE_QUERY_KEYS.detail(data.id) });
      queryClient.invalidateQueries({ queryKey: SCHEDULE_QUERY_KEYS.listByWorkspace(workspaceId) });
    },
  });
}

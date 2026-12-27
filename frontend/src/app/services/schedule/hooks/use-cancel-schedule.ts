import { useMutation, useQueryClient } from '@tanstack/react-query';

import { scheduleService } from '@services/schedule';
import { SCHEDULE_QUERY_KEYS } from './query-keys';

export function useCancelSchedule(workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (scheduleId: string) => scheduleService.cancel(scheduleId),
    onSuccess: (_data, scheduleId) => {
      queryClient.invalidateQueries({ queryKey: SCHEDULE_QUERY_KEYS.detail(scheduleId) });
      queryClient.invalidateQueries({ queryKey: SCHEDULE_QUERY_KEYS.listByWorkspace(workspaceId) });
    },
  });
}

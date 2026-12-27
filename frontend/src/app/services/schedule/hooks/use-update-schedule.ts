import { useMutation, useQueryClient } from '@tanstack/react-query';

import { scheduleService } from '@services/schedule';
import type { UpdateScheduleRequest } from '../types';
import { SCHEDULE_QUERY_KEYS } from './query-keys';

interface UpdateScheduleVariables {
  scheduleId: string;
  payload: UpdateScheduleRequest;
}

export function useUpdateSchedule(workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ scheduleId, payload }: UpdateScheduleVariables) =>
      scheduleService.update(scheduleId, payload),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: SCHEDULE_QUERY_KEYS.detail(data.id) });
      queryClient.invalidateQueries({ queryKey: SCHEDULE_QUERY_KEYS.listByWorkspace(workspaceId) });
    },
  });
}

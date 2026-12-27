import { useMutation, useQueryClient } from '@tanstack/react-query';

import { scheduleService } from '@services/schedule';
import { CONTENT_QUERY_KEYS } from '@services/content/hooks/query-keys';
import type { CreateScheduleRequest } from '../types';
import { SCHEDULE_QUERY_KEYS } from './query-keys';

export function useCreateSchedule(workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: CreateScheduleRequest) =>
      scheduleService.create(workspaceId, payload),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: SCHEDULE_QUERY_KEYS.listByWorkspace(workspaceId) });
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.detail(data.content_id) });
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.listByWorkspace(workspaceId) });
    },
  });
}

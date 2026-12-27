import { useQuery } from '@tanstack/react-query';

import { scheduleService } from '@services/schedule';
import type { ScheduleListItem } from '../types';
import { SCHEDULE_QUERY_KEYS } from './query-keys';

export function useListSchedules(workspaceId: string | undefined) {
  const { data, isLoading, error } = useQuery<ScheduleListItem[]>({
    queryKey: SCHEDULE_QUERY_KEYS.listByWorkspace(workspaceId!),
    queryFn: async () => {
      const response = await scheduleService.listByWorkspace(workspaceId!);
      return response.items;
    },
    enabled: !!workspaceId,
  });

  return { schedules: data ?? [], isLoading, error };
}

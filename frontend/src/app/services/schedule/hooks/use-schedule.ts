import { useQuery } from '@tanstack/react-query';

import { scheduleService } from '@services/schedule';
import type { ScheduleDetail } from '../types';
import { SCHEDULE_QUERY_KEYS } from './query-keys';

export function useSchedule(scheduleId: string | undefined) {
  const { data, isLoading, error } = useQuery<ScheduleDetail>({
    queryKey: SCHEDULE_QUERY_KEYS.detail(scheduleId!),
    queryFn: () => scheduleService.getById(scheduleId!),
    enabled: !!scheduleId,
  });

  return { schedule: data, isLoading, error };
}

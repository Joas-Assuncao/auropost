import { useQuery } from '@tanstack/react-query';

import { calendarService } from '../calendar.service';
import type { CalendarItem } from '../types';
import { CALENDAR_QUERY_KEYS } from './query-keys';

export function useCalendar(workspaceId: string | undefined, year: number, month: number) {
  const { data, isLoading, error } = useQuery<CalendarItem[]>({
    queryKey: CALENDAR_QUERY_KEYS.byMonth(workspaceId!, year, month),
    queryFn: async () => {
      const response = await calendarService.listByMonth(workspaceId!, year, month);
      return response.items;
    },
    enabled: !!workspaceId,
    staleTime: 5 * 60 * 1000,
  });

  return { items: data ?? [], isLoading, error };
}

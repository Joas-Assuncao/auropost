import { useMemo, useState } from 'react';
import { useNavigate } from '@tanstack/react-router';
import { useCalendar } from '@services/calendar/hooks/use-calendar';
import type { CalendarItem } from '@services/calendar/types';

export function useCalendarPageModel(workspaceId: string) {
  const today = new Date();
  const navigate = useNavigate();
  const [currentDate, setCurrentDate] = useState(
    new Date(today.getFullYear(), today.getMonth(), 1),
  );

  const year = currentDate.getFullYear();
  const month = currentDate.getMonth() + 1;

  const { items, isLoading, error } = useCalendar(workspaceId, year, month);

  const itemsByDay = useMemo(() => {
    const map = new Map<number, CalendarItem[]>();
    for (const item of items) {
      const day = new Date(item.scheduled_at).getDate();
      const existing = map.get(day) ?? [];
      map.set(day, [...existing, item]);
    }
    return map;
  }, [items]);

  const goToPrevMonth = () =>
    setCurrentDate((d) => new Date(d.getFullYear(), d.getMonth() - 1, 1));

  const goToNextMonth = () =>
    setCurrentDate((d) => new Date(d.getFullYear(), d.getMonth() + 1, 1));

  const goToToday = () =>
    setCurrentDate(new Date(today.getFullYear(), today.getMonth(), 1));

  const onItemClick = (publicationId: string) => {
    navigate({
      to: '/workspaces/$workspaceId/schedules/$scheduleId',
      params: { workspaceId, scheduleId: publicationId },
    });
  };

  return {
    currentDate,
    year,
    month,
    items,
    itemsByDay,
    isLoading,
    error,
    goToPrevMonth,
    goToNextMonth,
    goToToday,
    onItemClick,
  };
}

export type CalendarPageModel = ReturnType<typeof useCalendarPageModel>;
export type { CalendarItem };
